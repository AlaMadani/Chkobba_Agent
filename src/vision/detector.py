import cv2
import numpy as np
from typing import List, Dict
from ultralytics import YOLO
from src.config import GameConfig
from src.logic.data_models import Card, Suit


class VisionDetector:
    def __init__(self):
        print(f"Chargement du modèle YOLO depuis {GameConfig.YOLO_MODEL_PATH}...")
        self.model = YOLO(GameConfig.YOLO_MODEL_PATH)

    def is_my_turn(self, frame: np.ndarray) -> bool:
        try:
            y1, y2, x1, x2 = GameConfig.TURN_DOT_ROI
        except AttributeError:
            y1, y2, x1, x2 = 1250, 1400, 350, 600

        # SÉCURITÉ : Si l'image est plus petite que la zone à découper (ex: pub en paysage)
        h, w = frame.shape[:2]
        if h < y2 or w < x2:
            return False

        dot_crop = frame[y1:y2, x1:x2]
        cv2.imwrite("turn.jpg", dot_crop)

        # Double sécurité
        if dot_crop.size == 0:
            return False

        hsv_crop = cv2.cvtColor(dot_crop, cv2.COLOR_BGR2HSV)

        lower_green = np.array([45, 80, 100])
        upper_green = np.array([85, 255, 255])
        mask = cv2.inRange(hsv_crop, lower_green, upper_green)

        green_ratio = cv2.countNonZero(mask) / (mask.shape[0] * mask.shape[1])
        threshold = getattr(GameConfig, "TURN_DOT_THRESHOLD", 0.05)

        return green_ratio > threshold

    def detect_ui_state(self, frame: np.ndarray) -> str:
        """
        Détecte l'état global de l'interface (Menus / Jeu) via l'analyse de couleurs HSV.
        Retourne : "MENU_COMMENCER", "FIN_MANCHE", "FIN_PARTIE" ou "EN_JEU"
        """
        h, w = frame.shape[:2]
        hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # --- Détection du bouton jaune COMMENCER (Bas centre) ---
        lower_yellow = np.array([20, 100, 100])
        upper_yellow = np.array([40, 255, 255])
        commencer_roi = hsv_frame[
            int(h * 0.85) : int(h * 1), int(w * 0.3) : int(w * 0.7)
        ]
        cv2.imwrite("commencer.jpg", commencer_roi)
        mask_yellow = cv2.inRange(commencer_roi, lower_yellow, upper_yellow)

        if cv2.countNonZero(mask_yellow) > (
            mask_yellow.shape[0] * mask_yellow.shape[1] * 0.2
        ):
            return "MENU_COMMENCER"

        # --- Détection des boutons bleus de fin ---
        # Le bleu de l'UI est environ H=90 à 130
        lower_blue = np.array([90, 100, 100])
        upper_blue = np.array([130, 255, 255])

        # ROI Bouton Droit (Jarya jdida ou moitié droite du grand Quitter)
        btn_right_roi = hsv_frame[
            int(h * 0.80) : int(h * 0.95), int(w * 0.55) : int(w * 0.9)
        ]
        cv2.imwrite("jarya.jpg", btn_right_roi)
        mask_blue_right = cv2.inRange(btn_right_roi, lower_blue, upper_blue)
        is_blue_right = cv2.countNonZero(mask_blue_right) > (
            mask_blue_right.shape[0] * mask_blue_right.shape[1] * 0.2
        )

        # ROI Bouton Gauche (Quitter blanc de fin manche, ou moitié gauche du grand Quitter bleu)
        btn_left_roi = hsv_frame[
            int(h * 0.80) : int(h * 0.95), int(w * 0.1) : int(w * 0.45)
        ]
        cv2.imwrite("blueleft.jpg", btn_left_roi)
        mask_blue_left = cv2.inRange(btn_left_roi, lower_blue, upper_blue)
        is_blue_left = cv2.countNonZero(mask_blue_left) > (
            mask_blue_left.shape[0] * mask_blue_left.shape[1] * 0.2
        )

        # Logique de différenciation
        if is_blue_right and not is_blue_left:
            # Bleu à droite, Blanc à gauche = "Jarya jdida !" vs "Quitter" (Petit)
            return "FIN_MANCHE"
        elif is_blue_left and is_blue_right:
            # Bleu partout = Grand bouton bleu "Quitter" central
            return "FIN_PARTIE"

        return "EN_JEU"

    def detect_cards(
        self, frame: np.ndarray, roi: tuple, conf: float = None, is_popup: bool = False
    ) -> List[dict]:
        y1, y2, x1, x2 = roi
        crop = frame[y1:y2, x1:x2]

        if conf is None:
            conf = GameConfig.YOLO_CONFIDENCE

        detected_cards = []
        results = self.model(crop, conf=conf, verbose=False)

        for r in results:
            for box in r.boxes:
                class_id = int(box.cls[0])
                class_name = self.model.names[class_id]

                if class_name == "dos":
                    continue

                try:
                    val_str, suit_str = class_name.split("_")
                    val = int(val_str)
                    suit = Suit[suit_str.upper()]
                except Exception as e:
                    print(f"Erreur de parsing pour la classe {class_name}: {e}")
                    continue

                x_min, y_min, x_max, y_max = box.xyxy[0].cpu().numpy()
                center_x_roi = (x_min + x_max) / 2.0
                center_y_roi = (y_min + y_max) / 2.0

                abs_x = int(center_x_roi + x1)
                abs_y = int(center_y_roi + y1)

                detected_cards.append(
                    {
                        "card": Card(val, suit),
                        "x": abs_x,
                        "y": abs_y,
                        "class_name": class_name,
                    }
                )

        if is_popup:
            if len(detected_cards) > 0:
                cv2.imwrite("debug_popup_detected.jpg", crop)
            else:
                cv2.imwrite("debug_popup_live.jpg", crop)

        return detected_cards
