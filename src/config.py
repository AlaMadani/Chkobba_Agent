SCREEN_WIDTH = 480
SCREEN_HEIGHT = 899

# Reference resolution where your values worked perfectly
REF_W, REF_H = 720, 1612

# Uniform scale based on width (how most portrait mobile games scale UI)
SCALE = SCREEN_WIDTH / REF_W  # 480 / 720 = 0.6667


def from_bottom(ref_y):
    """Keeps bottom-anchored UI elements at the exact same scaled distance from the bottom."""
    dist_from_bottom = REF_H - ref_y
    return int(SCREEN_HEIGHT - (dist_from_bottom * SCALE))


def from_top(ref_y):
    """Keeps top-anchored UI elements at the exact same scaled distance from the top."""
    return int(ref_y * SCALE)


def scale_x(ref_x):
    return int(ref_x * SCALE)


class GameConfig:
    # ---------------------------------------------------------
    # PARAMÈTRES YOLO (NOUVEAU)
    # ---------------------------------------------------------
    YOLO_MODEL_PATH = "assets/best.pt"
    YOLO_CONFIDENCE = 0.5  # Seuil de détection (50%)

    # ---------------------------------------------------------
    # SCALABLE ROIs & BUTTONS (Works across different aspect ratios)
    # ---------------------------------------------------------
    # 1. Popup adversaire (Top-anchored)
    POPUP_ROI = (
        from_top(int(REF_H * 0.15)),
        from_top(int(REF_H * 0.31)),
        0,
        SCREEN_WIDTH,
    )

    # 2. La table (Centered around screen midpoint)
    TABLE_HALF_H = int((REF_H * 0.125) * SCALE)
    TABLE_CENTER_Y = int(SCREEN_HEIGHT * 0.525)
    TABLE_ROI = (
        TABLE_CENTER_Y - TABLE_HALF_H,
        TABLE_CENTER_Y + TABLE_HALF_H,
        0,
        SCREEN_WIDTH,
    )

    # 3. Main du joueur (Bottom-anchored)
    HAND_ROI = (from_bottom(int(REF_H * 0.75)), SCREEN_HEIGHT, 0, SCREEN_WIDTH)

    # 4. Boutons ADB (Bottom-anchored)
    BTN_7OT_X = scale_x(int(REF_W * 0.50))  # 240
    BTN_7OT_Y = from_bottom(int(REF_H * 0.72))  # ~598 (66.5% of 899 instead of 647)

    BTN_KOUL_X = scale_x(int(REF_W * 0.70))  # 336
    BTN_KOUL_Y = from_bottom(int(REF_H * 0.72))  # ~598

    # ---------------------------------------------------------
    # COORDONNÉES DES BOUTONS DE NAVIGATION (MENUS / FINS)
    # ---------------------------------------------------------
    # Grand bouton jaune "COMMENCER" (Bas de l'écran)
    BTN_COMMENCER_X = int(SCREEN_WIDTH * 0.5)
    BTN_COMMENCER_Y = int(SCREEN_HEIGHT * 0.95)

    # Bouton "Jarya jdida !" (À droite dans le popup de fin de manche)
    BTN_JARYA_JDIDA_X = int(SCREEN_WIDTH * 0.72)
    BTN_JARYA_JDIDA_Y = int(SCREEN_HEIGHT * 0.83)

    # Petit bouton blanc "Quitter" (À gauche dans le popup de fin de manche)
    BTN_QUITTER_MANCHE_X = int(SCREEN_WIDTH * 0.28)
    BTN_QUITTER_MANCHE_Y = int(SCREEN_HEIGHT * 0.83)

    # Grand bouton bleu "Quitter" (Centré dans le popup de victoire/défaite finale)
    BTN_QUITTER_PARTIE_X = int(SCREEN_WIDTH * 0.5)
    BTN_QUITTER_PARTIE_Y = int(SCREEN_HEIGHT * 0.83)

    # ---------------------------------------------------------
    # DÉTECTION DU TOUR (POINT VERT)
    # ---------------------------------------------------------
    # Coordonnées validées grâce à debug_roi.jpg
    TURN_DOT_ROI = [697, 781, 233, 400]

    # Seuil pour valider le tour (présence du point vert)
    TURN_DOT_THRESHOLD = 0.01
