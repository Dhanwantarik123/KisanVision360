# ============================================================
# KISANVISION360+ | DISEASE DETECTION ROUTES
# File: routes/disease.py
# ============================================================

import os
import io
import logging
from pathlib import Path
from datetime import datetime

import numpy as np

from flask import (
    Blueprint,
    render_template,
    request,
    jsonify,
    session,
    redirect,
    url_for,
    flash
)

from werkzeug.utils import secure_filename


# ============================================================
# TENSORFLOW / KERAS
# ============================================================

try:
    import tensorflow as tf
    from tensorflow.keras.models import load_model
    from tensorflow.keras.preprocessing import image

    TENSORFLOW_AVAILABLE = True

except Exception as exc:

    tf = None
    load_model = None
    image = None

    TENSORFLOW_AVAILABLE = False

    logging.warning(
        "TensorFlow unavailable: %s",
        exc
    )


# ============================================================
# BLUEPRINT
# ============================================================

disease_bp = Blueprint(
    "disease",
    __name__,
    url_prefix=""
)


# ============================================================
# LOGGING
# ============================================================

logger = logging.getLogger(__name__)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(
    __file__
).resolve().parent.parent


MODEL_PATH = (
    BASE_DIR
    / "ai_models"
    / "disease_model.h5"
)


UPLOAD_FOLDER = (
    BASE_DIR
    / "static"
    / "uploads"
    / "disease"
)


UPLOAD_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# MODEL CONFIGURATION
# ============================================================

# YOUR MODEL:
# (None, 128, 128, 3)

IMG_SIZE = (
    128,
    128
)


MAX_IMAGE_SIZE_MB = 10

MAX_IMAGE_SIZE_BYTES = (
    MAX_IMAGE_SIZE_MB
    * 1024
    * 1024
)


ALLOWED_EXTENSIONS = {
    "jpg",
    "jpeg",
    "png",
    "webp"
}


# ============================================================
# 53 DISEASE CLASSES
# ============================================================

CLASS_NAMES = [

    "Apple_Apple_scab",
    "Apple_Black_rot",
    "Apple_Cedar_apple_rust",
    "Apple_healthy",

    "Cherry_including_sour_Powdery_mildew",
    "Cherry_including_sour_healthy",

    "Corn_maize_Cercospora_leaf_spot_Gray_leaf_spot",
    "Corn_maize_Common_rust",
    "Corn_maize_Northern_Leaf_Blight",
    "Corn_maize_healthy",

    "Cotton_bacterial_blight",
    "Cotton_curl_virus",
    "Cotton_fussarium_wilt",
    "Cotton_healthy",

    "Grape_Black_rot",
    "Grape_Esca_Black_Measles",
    "Grape_Leaf_blight_Isariopsis_Leaf_Spot",
    "Grape_healthy",

    "Orange_Haunglongbing_Citrus_greening",
    "Orange_Healthy_Leaf",

    "Peach_Bacterial_spot",
    "Peach_healthy",

    "Pepper_bell_Bacterial_spot",
    "Pepper_bell_healthy",

    "Potato_Early_blight",
    "Potato_Late_blight",
    "Potato_healthy",

    "Rice_brown_spot",
    "Rice_healthy",
    "Rice_hispa",
    "Rice_leaf_blast",
    "Rice_neck_blast",

    "Soybean_bacterial_blight",
    "Soybean_caterpillar",
    "Soybean_diabrotica_speciosa",
    "Soybean_downy_mildew",
    "Soybean_healthy",
    "Soybean_mosaic_virus",
    "Soybean_powdery_mildew",
    "Soybean_rust",
    "Soybean_southern_blight",

    "Strawberry_Leaf_scorch",
    "Strawberry_healthy",

    "Tomato_Bacterial_spot",
    "Tomato_Early_blight",
    "Tomato_Late_blight",
    "Tomato_Leaf_Mold",
    "Tomato_Septoria_leaf_spot",
    "Tomato_Spider_mites_Two-spotted_spider_mite",
    "Tomato_Target_Spot",
    "Tomato_Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato_Tomato_mosaic_virus",
    "Tomato_healthy"
]


# ============================================================
# VERIFY CLASS COUNT
# ============================================================

print("=" * 70)

print(
    "[DISEASE] CLASS COUNT:",
    len(CLASS_NAMES)
)

print("=" * 70)


# ============================================================
# DISEASE INFORMATION
# ============================================================

DISEASE_INFO = {'Apple_Apple_scab': {'display_name': 'Apple - Apple Scab',
                      'status': 'Disease Detected',
                      'risk': 'High',
                      'severity': 'High',
                      'symptoms': ['Small olive-brown or dark brown spots may appear on the '
                                   'leaves.',
                                   'The spots may become darker and larger over time.',
                                   'Rough, scaly marks may appear on the apples.',
                                   'Badly affected leaves may become weak or dry.'],
                      'treatment': ['Check the affected plant and nearby plants for the same '
                                    'signs. Compare leaves, stems and fruits before deciding what '
                                    'treatment is needed.',
                                    'Remove leaves, fruits or plant parts that are badly affected, '
                                    'if this is suitable for the crop. Keep them away from healthy '
                                    'plants and dispose of them safely according to local advice.',
                                    'Collect fallen infected leaves and damaged fruits from around '
                                    'the plants. Keep the field or orchard clean.',
                                    'Avoid watering over the leaves when possible. Water near the '
                                    'soil and allow wet leaves to dry.',
                                    'Ask a local agriculture officer to confirm the disease and '
                                    'recommend a treatment suitable for this crop and disease.',
                                    'If a fungicide is recommended, use only a product approved '
                                    'for this crop and disease. Follow the label for dose, mixing, '
                                    'timing, harvest waiting period and protective clothing. Never '
                                    'guess the dose or mix products unless the label allows it.',
                                    'Check the crop again over the next few days. If the problem '
                                    'spreads or the plant becomes worse, get advice from an '
                                    'agriculture expert before applying another treatment.'],
                      'prevention': ['Check the crop often so you can notice new spots, insects or '
                                     'changes early.',
                                     'Remove fallen leaves and damaged plant parts from the field; '
                                     'dispose of them safely.',
                                     'Keep enough space between plants and manage crowded growth '
                                     'so air can move through the crop.',
                                     'Avoid splashing soil or water onto leaves. Water near the '
                                     'base of the plant when possible.',
                                     'Use healthy seeds or planting material, clean tools after '
                                     'use, and follow crop-rotation advice suitable for your '
                                     'area.']},
 'Apple_Black_rot': {'display_name': 'Apple - Black Rot',
                     'status': 'Disease Detected',
                     'risk': 'High',
                     'severity': 'High',
                     'symptoms': ['Brown circular leaf spots or damaged areas may appear.',
                                  'Fruit may develop dark rotting areas.',
                                  'Affected tissue can become black.'],
                     'treatment': ['Check the affected plant and nearby plants for the same signs. '
                                   'Compare leaves, stems and fruits before deciding what '
                                   'treatment is needed.',
                                   'Remove leaves, fruits or plant parts that are badly affected, '
                                   'if this is suitable for the crop. Keep them away from healthy '
                                   'plants and dispose of them safely according to local advice.',
                                   'Collect fallen infected leaves and damaged fruits from around '
                                   'the plants. Keep the field or orchard clean.',
                                   'Avoid watering over the leaves when possible. Water near the '
                                   'soil and allow wet leaves to dry.',
                                   'Ask a local agriculture officer to confirm the disease and '
                                   'recommend a treatment suitable for this crop and disease.',
                                   'If a fungicide is recommended, use only a product approved for '
                                   'this crop and disease. Follow the label for dose, mixing, '
                                   'timing, harvest waiting period and protective clothing. Never '
                                   'guess the dose or mix products unless the label allows it.',
                                   'Check the crop again over the next few days. If the problem '
                                   'spreads or the plant becomes worse, get advice from an '
                                   'agriculture expert before applying another treatment.'],
                     'prevention': ['Check the crop often so you can notice new spots, insects or '
                                    'changes early.',
                                    'Remove fallen leaves and damaged plant parts from the field; '
                                    'dispose of them safely.',
                                    'Keep enough space between plants and manage crowded growth so '
                                    'air can move through the crop.',
                                    'Avoid splashing soil or water onto leaves. Water near the '
                                    'base of the plant when possible.',
                                    'Use healthy seeds or planting material, clean tools after '
                                    'use, and follow crop-rotation advice suitable for your '
                                    'area.']},
 'Apple_Cedar_apple_rust': {'display_name': 'Apple - Cedar Apple Rust',
                            'status': 'Disease Detected',
                            'risk': 'Medium',
                            'severity': 'Medium',
                            'symptoms': ['Yellow-orange spots may develop on leaves.',
                                         'Spots can enlarge over time.',
                                         'leaves falling early may happen.'],
                            'treatment': ['Check the affected plant and nearby plants for the same '
                                          'signs. Compare leaves, stems and fruits before deciding '
                                          'what treatment is needed.',
                                          'Remove leaves, fruits or plant parts that are badly '
                                          'affected, if this is suitable for the crop. Keep them '
                                          'away from healthy plants and dispose of them safely '
                                          'according to local advice.',
                                          'Collect fallen infected leaves and damaged fruits from '
                                          'around the plants. Keep the field or orchard clean.',
                                          'Avoid watering over the leaves when possible. Water '
                                          'near the soil and allow wet leaves to dry.',
                                          'Ask a local agriculture officer to confirm the disease '
                                          'and recommend a treatment suitable for this crop and '
                                          'disease.',
                                          'If a fungicide is recommended, use only a product '
                                          'approved for this crop and disease. Follow the label '
                                          'for dose, mixing, timing, harvest waiting period and '
                                          'protective clothing. Never guess the dose or mix '
                                          'products unless the label allows it.',
                                          'Check the crop again over the next few days. If the '
                                          'problem spreads or the plant becomes worse, get advice '
                                          'from an agriculture expert before applying another '
                                          'treatment.'],
                            'prevention': ['Check the crop often so you can notice new spots, '
                                           'insects or changes early.',
                                           'Remove fallen leaves and damaged plant parts from the '
                                           'field; dispose of them safely.',
                                           'Keep enough space between plants and manage crowded '
                                           'growth so air can move through the crop.',
                                           'Avoid splashing soil or water onto leaves. Water near '
                                           'the base of the plant when possible.',
                                           'Use healthy seeds or planting material, clean tools '
                                           'after use, and follow crop-rotation advice suitable '
                                           'for your area.']},
 'Apple_healthy': {'display_name': 'Apple - Healthy',
                   'status': 'Healthy',
                   'risk': 'Low',
                   'severity': 'None',
                   'symptoms': ['No major disease pattern detected.',
                                'The image was classified as healthy.'],
                   'treatment': ['No disease treatment is needed based on this photo. Keep '
                                 'checking your apple plants because problems can appear later.',
                                 'Water the crop according to its needs and avoid keeping the soil '
                                 'too wet or too dry.',
                                 'Use balanced manure or fertilizer based on soil needs and local '
                                 'agriculture advice.',
                                 'If you notice new spots, wilting or unusual growth, take another '
                                 'clear photo and ask an agriculture expert.'],
                   'prevention': ['Check your apple plants often, including the underside of '
                                  'leaves.',
                                  'Water carefully and avoid keeping leaves wet for a long time.',
                                  'Keep the field clean and remove badly damaged plant parts.',
                                  'Use healthy seeds or planting material and follow local '
                                  'crop-care advice.']},
 'Cherry_including_sour_Powdery_mildew': {'display_name': 'Cherry - Powdery Mildew',
                                          'status': 'Disease Detected',
                                          'risk': 'Medium',
                                          'severity': 'Medium',
                                          'symptoms': ['White white powder-like coating may appear '
                                                       'on leaves.',
                                                       'Young leaves may become twisted or '
                                                       'misshapen.',
                                                       'Plant growth can be affected.'],
                                          'treatment': ['Check the affected plant and nearby '
                                                        'plants for the same signs. Compare '
                                                        'leaves, stems and fruits before deciding '
                                                        'what treatment is needed.',
                                                        'Remove leaves, fruits or plant parts that '
                                                        'are badly affected, if this is suitable '
                                                        'for the crop. Keep them away from healthy '
                                                        'plants and dispose of them safely '
                                                        'according to local advice.',
                                                        'Collect fallen infected leaves and '
                                                        'damaged fruits from around the plants. '
                                                        'Keep the field or orchard clean.',
                                                        'Avoid watering over the leaves when '
                                                        'possible. Water near the soil and allow '
                                                        'wet leaves to dry.',
                                                        'Ask a local agriculture officer to '
                                                        'confirm the disease and recommend a '
                                                        'treatment suitable for this crop and '
                                                        'disease.',
                                                        'If a fungicide is recommended, use only a '
                                                        'product approved for this crop and '
                                                        'disease. Follow the label for dose, '
                                                        'mixing, timing, harvest waiting period '
                                                        'and protective clothing. Never guess the '
                                                        'dose or mix products unless the label '
                                                        'allows it.',
                                                        'Check the crop again over the next few '
                                                        'days. If the problem spreads or the plant '
                                                        'becomes worse, get advice from an '
                                                        'agriculture expert before applying '
                                                        'another treatment.'],
                                          'prevention': ['Check the crop often so you can notice '
                                                         'new spots, insects or changes early.',
                                                         'Remove fallen leaves and damaged plant '
                                                         'parts from the field; dispose of them '
                                                         'safely.',
                                                         'Keep enough space between plants and '
                                                         'manage crowded growth so air can move '
                                                         'through the crop.',
                                                         'Avoid splashing soil or water onto '
                                                         'leaves. Water near the base of the plant '
                                                         'when possible.',
                                                         'Use healthy seeds or planting material, '
                                                         'clean tools after use, and follow '
                                                         'crop-rotation advice suitable for your '
                                                         'area.']},
 'Cherry_including_sour_healthy': {'display_name': 'Cherry - Healthy',
                                   'status': 'Healthy',
                                   'risk': 'Low',
                                   'severity': 'None',
                                   'symptoms': ['No major disease pattern detected.',
                                                'The image was classified as healthy.'],
                                   'treatment': ['No disease treatment is needed based on this '
                                                 'photo. Keep checking your cherry plants because '
                                                 'problems can appear later.',
                                                 'Water the crop according to its needs and avoid '
                                                 'keeping the soil too wet or too dry.',
                                                 'Use balanced manure or fertilizer based on soil '
                                                 'needs and local agriculture advice.',
                                                 'If you notice new spots, wilting or unusual '
                                                 'growth, take another clear photo and ask an '
                                                 'agriculture expert.'],
                                   'prevention': ['Check your cherry plants often, including the '
                                                  'underside of leaves.',
                                                  'Water carefully and avoid keeping leaves wet '
                                                  'for a long time.',
                                                  'Keep the field clean and remove badly damaged '
                                                  'plant parts.',
                                                  'Use healthy seeds or planting material and '
                                                  'follow local crop-care advice.']},
 'Corn_maize_Cercospora_leaf_spot_Gray_leaf_spot': {'display_name': 'Corn - Cercospora / Gray Leaf '
                                                                    'Spot',
                                                    'status': 'Disease Detected',
                                                    'risk': 'High',
                                                    'severity': 'High',
                                                    'symptoms': ['Gray or brown rectangular leaf '
                                                                 'spots or damaged areas may '
                                                                 'appear.',
                                                                 'spots or damaged areas can '
                                                                 'expand along leaf veins.',
                                                                 'Severe infection can reduce '
                                                                 'healthy leaf area.'],
                                                    'treatment': ['Check the affected plant and '
                                                                  'nearby plants for the same '
                                                                  'signs. Compare leaves, stems '
                                                                  'and fruits before deciding what '
                                                                  'treatment is needed.',
                                                                  'Remove leaves, fruits or plant '
                                                                  'parts that are badly affected, '
                                                                  'if this is suitable for the '
                                                                  'crop. Keep them away from '
                                                                  'healthy plants and dispose of '
                                                                  'them safely according to local '
                                                                  'advice.',
                                                                  'Collect fallen infected leaves '
                                                                  'and damaged fruits from around '
                                                                  'the plants. Keep the field or '
                                                                  'orchard clean.',
                                                                  'Avoid watering over the leaves '
                                                                  'when possible. Water near the '
                                                                  'soil and allow wet leaves to '
                                                                  'dry.',
                                                                  'Ask a local agriculture officer '
                                                                  'to confirm the disease and '
                                                                  'recommend a treatment suitable '
                                                                  'for this crop and disease.',
                                                                  'If a fungicide is recommended, '
                                                                  'use only a product approved for '
                                                                  'this crop and disease. Follow '
                                                                  'the label for dose, mixing, '
                                                                  'timing, harvest waiting period '
                                                                  'and protective clothing. Never '
                                                                  'guess the dose or mix products '
                                                                  'unless the label allows it.',
                                                                  'Check the crop again over the '
                                                                  'next few days. If the problem '
                                                                  'spreads or the plant becomes '
                                                                  'worse, get advice from an '
                                                                  'agriculture expert before '
                                                                  'applying another treatment.'],
                                                    'prevention': ['Check the crop often so you '
                                                                   'can notice new spots, insects '
                                                                   'or changes early.',
                                                                   'Remove fallen leaves and '
                                                                   'damaged plant parts from the '
                                                                   'field; dispose of them safely.',
                                                                   'Keep enough space between '
                                                                   'plants and manage crowded '
                                                                   'growth so air can move through '
                                                                   'the crop.',
                                                                   'Avoid splashing soil or water '
                                                                   'onto leaves. Water near the '
                                                                   'base of the plant when '
                                                                   'possible.',
                                                                   'Use healthy seeds or planting '
                                                                   'material, clean tools after '
                                                                   'use, and follow crop-rotation '
                                                                   'advice suitable for your '
                                                                   'area.']},
 'Corn_maize_Common_rust': {'display_name': 'Corn - Common Rust',
                            'status': 'Disease Detected',
                            'risk': 'Medium',
                            'severity': 'Medium',
                            'symptoms': ['orange-brown small raised spots may appear on leaves.',
                                         'small raised spots can occur on both leaf surfaces.',
                                         'Severe infection may reduce healthy leaf area.'],
                            'treatment': ['Check the affected plant and nearby plants for the same '
                                          'signs. Compare leaves, stems and fruits before deciding '
                                          'what treatment is needed.',
                                          'Remove leaves, fruits or plant parts that are badly '
                                          'affected, if this is suitable for the crop. Keep them '
                                          'away from healthy plants and dispose of them safely '
                                          'according to local advice.',
                                          'Collect fallen infected leaves and damaged fruits from '
                                          'around the plants. Keep the field or orchard clean.',
                                          'Avoid watering over the leaves when possible. Water '
                                          'near the soil and allow wet leaves to dry.',
                                          'Ask a local agriculture officer to confirm the disease '
                                          'and recommend a treatment suitable for this crop and '
                                          'disease.',
                                          'If a fungicide is recommended, use only a product '
                                          'approved for this crop and disease. Follow the label '
                                          'for dose, mixing, timing, harvest waiting period and '
                                          'protective clothing. Never guess the dose or mix '
                                          'products unless the label allows it.',
                                          'Check the crop again over the next few days. If the '
                                          'problem spreads or the plant becomes worse, get advice '
                                          'from an agriculture expert before applying another '
                                          'treatment.'],
                            'prevention': ['Check the crop often so you can notice new spots, '
                                           'insects or changes early.',
                                           'Remove fallen leaves and damaged plant parts from the '
                                           'field; dispose of them safely.',
                                           'Keep enough space between plants and manage crowded '
                                           'growth so air can move through the crop.',
                                           'Avoid splashing soil or water onto leaves. Water near '
                                           'the base of the plant when possible.',
                                           'Use healthy seeds or planting material, clean tools '
                                           'after use, and follow crop-rotation advice suitable '
                                           'for your area.']},
 'Corn_maize_Northern_Leaf_Blight': {'display_name': 'Corn - Northern Leaf Blight',
                                     'status': 'Disease Detected',
                                     'risk': 'High',
                                     'severity': 'High',
                                     'symptoms': ['Long gray-green spots or damaged areas may '
                                                  'appear.',
                                                  'spots or damaged areas can enlarge along '
                                                  'leaves.',
                                                  'Severe infection may reduce leaf area.'],
                                     'treatment': ['Check the affected plant and nearby plants for '
                                                   'the same signs. Compare leaves, stems and '
                                                   'fruits before deciding what treatment is '
                                                   'needed.',
                                                   'Remove leaves, fruits or plant parts that are '
                                                   'badly affected, if this is suitable for the '
                                                   'crop. Keep them away from healthy plants and '
                                                   'dispose of them safely according to local '
                                                   'advice.',
                                                   'Collect fallen infected leaves and damaged '
                                                   'fruits from around the plants. Keep the field '
                                                   'or orchard clean.',
                                                   'Avoid watering over the leaves when possible. '
                                                   'Water near the soil and allow wet leaves to '
                                                   'dry.',
                                                   'Ask a local agriculture officer to confirm the '
                                                   'disease and recommend a treatment suitable for '
                                                   'this crop and disease.',
                                                   'If a fungicide is recommended, use only a '
                                                   'product approved for this crop and disease. '
                                                   'Follow the label for dose, mixing, timing, '
                                                   'harvest waiting period and protective '
                                                   'clothing. Never guess the dose or mix products '
                                                   'unless the label allows it.',
                                                   'Check the crop again over the next few days. '
                                                   'If the problem spreads or the plant becomes '
                                                   'worse, get advice from an agriculture expert '
                                                   'before applying another treatment.'],
                                     'prevention': ['Check the crop often so you can notice new '
                                                    'spots, insects or changes early.',
                                                    'Remove fallen leaves and damaged plant parts '
                                                    'from the field; dispose of them safely.',
                                                    'Keep enough space between plants and manage '
                                                    'crowded growth so air can move through the '
                                                    'crop.',
                                                    'Avoid splashing soil or water onto leaves. '
                                                    'Water near the base of the plant when '
                                                    'possible.',
                                                    'Use healthy seeds or planting material, clean '
                                                    'tools after use, and follow crop-rotation '
                                                    'advice suitable for your area.']},
 'Corn_maize_healthy': {'display_name': 'Corn - Healthy',
                        'status': 'Healthy',
                        'risk': 'Low',
                        'severity': 'None',
                        'symptoms': ['No major disease pattern detected.',
                                     'The image was classified as healthy.'],
                        'treatment': ['No disease treatment is needed based on this photo. Keep '
                                      'checking your corn plants because problems can appear '
                                      'later.',
                                      'Water the crop according to its needs and avoid keeping the '
                                      'soil too wet or too dry.',
                                      'Use balanced manure or fertilizer based on soil needs and '
                                      'local agriculture advice.',
                                      'If you notice new spots, wilting or unusual growth, take '
                                      'another clear photo and ask an agriculture expert.'],
                        'prevention': ['Check your corn plants often, including the underside of '
                                       'leaves.',
                                       'Water carefully and avoid keeping leaves wet for a long '
                                       'time.',
                                       'Keep the field clean and remove badly damaged plant parts.',
                                       'Use healthy seeds or planting material and follow local '
                                       'crop-care advice.']},
 'Cotton_bacterial_blight': {'display_name': 'Cotton - Bacterial Blight',
                             'status': 'Disease Detected',
                             'risk': 'High',
                             'severity': 'High',
                             'symptoms': ['wet-looking spots may appear.',
                                          'Brown or dark spots or damaged areas may appear.',
                                          'Leaves may dry progressively.'],
                             'treatment': ['Check the affected plant and nearby plants for the '
                                           'same signs. Compare leaves, stems and fruits before '
                                           'deciding what treatment is needed.',
                                           'Remove badly affected leaves or plant parts only when '
                                           'it can be done without spreading the problem. Put '
                                           'removed material in a bag or container; do not leave '
                                           'it beside healthy plants.',
                                           'Avoid working among wet plants, because water and '
                                           'handling can spread some bacterial problems.',
                                           'Water near the soil instead of splashing water onto '
                                           'leaves. Clean tools after use on affected plants.',
                                           'Ask a local agriculture officer to confirm the disease '
                                           'and advise whether any approved treatment is useful. '
                                           'Do not use a fungicide unless an expert confirms it is '
                                           'suitable.',
                                           'Check the crop again over the next few days. If the '
                                           'problem spreads or the plant becomes worse, get advice '
                                           'from an agriculture expert before applying another '
                                           'treatment.'],
                             'prevention': ['Check the crop often so you can notice new spots, '
                                            'insects or changes early.',
                                            'Remove fallen leaves and damaged plant parts from the '
                                            'field; dispose of them safely.',
                                            'Keep enough space between plants and manage crowded '
                                            'growth so air can move through the crop.',
                                            'Avoid splashing soil or water onto leaves. Water near '
                                            'the base of the plant when possible.',
                                            'Use healthy seeds or planting material, clean tools '
                                            'after use, and follow crop-rotation advice suitable '
                                            'for your area.']},
 'Cotton_curl_virus': {'display_name': 'Cotton - Curl Virus',
                       'status': 'Disease Detected',
                       'risk': 'High',
                       'severity': 'High',
                       'symptoms': ['Leaves may curl.',
                                    'Leaves may become twisted or misshapen.',
                                    'Plant growth can become slow or poor.'],
                       'treatment': ['Check the affected plant and nearby plants for the same '
                                     'signs. Compare leaves, stems and fruits before deciding what '
                                     'treatment is needed.',
                                     'There may be no spray that cures a plant once a virus has '
                                     'infected it. Do not spend money on a product that claims to '
                                     'cure the virus without trusted local advice.',
                                     'Mark the affected plants and ask an agriculture officer to '
                                     'confirm the problem. Remove badly affected plants only if '
                                     'local crop advice recommends it.',
                                     'Check for insects that can spread the disease, such as '
                                     'whiteflies or aphids, and manage them using locally approved '
                                     'methods.',
                                     'Clean tools after working on affected plants. Avoid moving '
                                     'from affected plants to healthy plants without cleaning your '
                                     'hands and tools.',
                                     'Check the crop again over the next few days. If the problem '
                                     'spreads or the plant becomes worse, get advice from an '
                                     'agriculture expert before applying another treatment.'],
                       'prevention': ['Check the crop often so you can notice new spots, insects '
                                      'or changes early.',
                                      'Remove fallen leaves and damaged plant parts from the '
                                      'field; dispose of them safely.',
                                      'Keep enough space between plants and manage crowded growth '
                                      'so air can move through the crop.',
                                      'Check plants regularly for insects that may spread disease '
                                      'or damage leaves. Use only locally approved control '
                                      'methods.',
                                      'Use healthy seeds or planting material, clean tools after '
                                      'use, and follow crop-rotation advice suitable for your '
                                      'area.']},
 'Cotton_fussarium_wilt': {'display_name': 'Cotton - Fusarium Wilt',
                           'status': 'Disease Detected',
                           'risk': 'High',
                           'severity': 'High',
                           'symptoms': ['Leaves may wilt gradually.',
                                        'Older leaves may turn yellow.',
                                        'Plant growth may become weak.'],
                           'treatment': ['Check the affected plant and nearby plants for the same '
                                         'signs. Compare leaves, stems and fruits before deciding '
                                         'what treatment is needed.',
                                         'Check whether the soil is too wet or poorly drained. '
                                         'Improve drainage where possible and avoid overwatering.',
                                         'Remove badly affected plants only after getting local '
                                         'advice, especially if the problem is spreading from the '
                                         'soil.',
                                         'Clean soil and plant material from tools and footwear '
                                         'before using them in another field.',
                                         'Ask an agriculture officer to confirm the cause of '
                                         'wilting. Different causes need different treatment, and '
                                         'a spray may not help.',
                                         'Check the crop again over the next few days. If the '
                                         'problem spreads or the plant becomes worse, get advice '
                                         'from an agriculture expert before applying another '
                                         'treatment.'],
                           'prevention': ['Check the crop often so you can notice new spots, '
                                          'insects or changes early.',
                                          'Remove fallen leaves and damaged plant parts from the '
                                          'field; dispose of them safely.',
                                          'Keep enough space between plants and manage crowded '
                                          'growth so air can move through the crop.',
                                          'Avoid splashing soil or water onto leaves. Water near '
                                          'the base of the plant when possible.',
                                          'Use healthy seeds or planting material, clean tools '
                                          'after use, and follow crop-rotation advice suitable for '
                                          'your area.']},
 'Cotton_healthy': {'display_name': 'Cotton - Healthy',
                    'status': 'Healthy',
                    'risk': 'Low',
                    'severity': 'None',
                    'symptoms': ['No major disease pattern detected.',
                                 'The image was classified as healthy.'],
                    'treatment': ['No disease treatment is needed based on this photo. Keep '
                                  'checking your cotton plants because problems can appear later.',
                                  'Water the crop according to its needs and avoid keeping the '
                                  'soil too wet or too dry.',
                                  'Use balanced manure or fertilizer based on soil needs and local '
                                  'agriculture advice.',
                                  'If you notice new spots, wilting or unusual growth, take '
                                  'another clear photo and ask an agriculture expert.'],
                    'prevention': ['Check your cotton plants often, including the underside of '
                                   'leaves.',
                                   'Water carefully and avoid keeping leaves wet for a long time.',
                                   'Keep the field clean and remove badly damaged plant parts.',
                                   'Use healthy seeds or planting material and follow local '
                                   'crop-care advice.']},
 'Grape_Black_rot': {'display_name': 'Grape - Black Rot',
                     'status': 'Disease Detected',
                     'risk': 'High',
                     'severity': 'High',
                     'symptoms': ['Brown circular leaf spots may appear.',
                                  'Dark spots or damaged areas can develop on fruit.',
                                  'Fruit may eventually become shriveled.'],
                     'treatment': ['Check the affected plant and nearby plants for the same signs. '
                                   'Compare leaves, stems and fruits before deciding what '
                                   'treatment is needed.',
                                   'Remove leaves, fruits or plant parts that are badly affected, '
                                   'if this is suitable for the crop. Keep them away from healthy '
                                   'plants and dispose of them safely according to local advice.',
                                   'Collect fallen infected leaves and damaged fruits from around '
                                   'the plants. Keep the field or orchard clean.',
                                   'Avoid watering over the leaves when possible. Water near the '
                                   'soil and allow wet leaves to dry.',
                                   'Ask a local agriculture officer to confirm the disease and '
                                   'recommend a treatment suitable for this crop and disease.',
                                   'If a fungicide is recommended, use only a product approved for '
                                   'this crop and disease. Follow the label for dose, mixing, '
                                   'timing, harvest waiting period and protective clothing. Never '
                                   'guess the dose or mix products unless the label allows it.',
                                   'Check the crop again over the next few days. If the problem '
                                   'spreads or the plant becomes worse, get advice from an '
                                   'agriculture expert before applying another treatment.'],
                     'prevention': ['Check the crop often so you can notice new spots, insects or '
                                    'changes early.',
                                    'Remove fallen leaves and damaged plant parts from the field; '
                                    'dispose of them safely.',
                                    'Keep enough space between plants and manage crowded growth so '
                                    'air can move through the crop.',
                                    'Avoid splashing soil or water onto leaves. Water near the '
                                    'base of the plant when possible.',
                                    'Use healthy seeds or planting material, clean tools after '
                                    'use, and follow crop-rotation advice suitable for your '
                                    'area.']},
 'Grape_Esca_Black_Measles': {'display_name': 'Grape - Esca / Black Measles',
                              'status': 'Disease Detected',
                              'risk': 'High',
                              'severity': 'High',
                              'symptoms': ['Leaf discoloration may appear.',
                                           'Dark spots can appear on fruit.',
                                           'Vine growth may decrease.'],
                              'treatment': ['Check the affected plant and nearby plants for the '
                                            'same signs. Compare leaves, stems and fruits before '
                                            'deciding what treatment is needed.',
                                            'Remove leaves, fruits or plant parts that are badly '
                                            'affected, if this is suitable for the crop. Keep them '
                                            'away from healthy plants and dispose of them safely '
                                            'according to local advice.',
                                            'Collect fallen infected leaves and damaged fruits '
                                            'from around the plants. Keep the field or orchard '
                                            'clean.',
                                            'Avoid watering over the leaves when possible. Water '
                                            'near the soil and allow wet leaves to dry.',
                                            'Ask a local agriculture officer to confirm the '
                                            'disease and recommend a treatment suitable for this '
                                            'crop and disease.',
                                            'If a fungicide is recommended, use only a product '
                                            'approved for this crop and disease. Follow the label '
                                            'for dose, mixing, timing, harvest waiting period and '
                                            'protective clothing. Never guess the dose or mix '
                                            'products unless the label allows it.',
                                            'Check the crop again over the next few days. If the '
                                            'problem spreads or the plant becomes worse, get '
                                            'advice from an agriculture expert before applying '
                                            'another treatment.'],
                              'prevention': ['Check the crop often so you can notice new spots, '
                                             'insects or changes early.',
                                             'Remove fallen leaves and damaged plant parts from '
                                             'the field; dispose of them safely.',
                                             'Keep enough space between plants and manage crowded '
                                             'growth so air can move through the crop.',
                                             'Avoid splashing soil or water onto leaves. Water '
                                             'near the base of the plant when possible.',
                                             'Use healthy seeds or planting material, clean tools '
                                             'after use, and follow crop-rotation advice suitable '
                                             'for your area.']},
 'Grape_Leaf_blight_Isariopsis_Leaf_Spot': {'display_name': 'Grape - Leaf Blight / Isariopsis Leaf '
                                                            'Spot',
                                            'status': 'Disease Detected',
                                            'risk': 'Medium',
                                            'severity': 'Medium',
                                            'symptoms': ['Dark leaf spots may appear.',
                                                         'Affected areas may expand.',
                                                         'Leaves may dry under severe infection.'],
                                            'treatment': ['Check the affected plant and nearby '
                                                          'plants for the same signs. Compare '
                                                          'leaves, stems and fruits before '
                                                          'deciding what treatment is needed.',
                                                          'Remove leaves, fruits or plant parts '
                                                          'that are badly affected, if this is '
                                                          'suitable for the crop. Keep them away '
                                                          'from healthy plants and dispose of them '
                                                          'safely according to local advice.',
                                                          'Collect fallen infected leaves and '
                                                          'damaged fruits from around the plants. '
                                                          'Keep the field or orchard clean.',
                                                          'Avoid watering over the leaves when '
                                                          'possible. Water near the soil and allow '
                                                          'wet leaves to dry.',
                                                          'Ask a local agriculture officer to '
                                                          'confirm the disease and recommend a '
                                                          'treatment suitable for this crop and '
                                                          'disease.',
                                                          'If a fungicide is recommended, use only '
                                                          'a product approved for this crop and '
                                                          'disease. Follow the label for dose, '
                                                          'mixing, timing, harvest waiting period '
                                                          'and protective clothing. Never guess '
                                                          'the dose or mix products unless the '
                                                          'label allows it.',
                                                          'Check the crop again over the next few '
                                                          'days. If the problem spreads or the '
                                                          'plant becomes worse, get advice from an '
                                                          'agriculture expert before applying '
                                                          'another treatment.'],
                                            'prevention': ['Check the crop often so you can notice '
                                                           'new spots, insects or changes early.',
                                                           'Remove fallen leaves and damaged plant '
                                                           'parts from the field; dispose of them '
                                                           'safely.',
                                                           'Keep enough space between plants and '
                                                           'manage crowded growth so air can move '
                                                           'through the crop.',
                                                           'Avoid splashing soil or water onto '
                                                           'leaves. Water near the base of the '
                                                           'plant when possible.',
                                                           'Use healthy seeds or planting '
                                                           'material, clean tools after use, and '
                                                           'follow crop-rotation advice suitable '
                                                           'for your area.']},
 'Grape_healthy': {'display_name': 'Grape - Healthy',
                   'status': 'Healthy',
                   'risk': 'Low',
                   'severity': 'None',
                   'symptoms': ['No major disease pattern detected.',
                                'The image was classified as healthy.'],
                   'treatment': ['No disease treatment is needed based on this photo. Keep '
                                 'checking your grape plants because problems can appear later.',
                                 'Water the crop according to its needs and avoid keeping the soil '
                                 'too wet or too dry.',
                                 'Use balanced manure or fertilizer based on soil needs and local '
                                 'agriculture advice.',
                                 'If you notice new spots, wilting or unusual growth, take another '
                                 'clear photo and ask an agriculture expert.'],
                   'prevention': ['Check your grape plants often, including the underside of '
                                  'leaves.',
                                  'Water carefully and avoid keeping leaves wet for a long time.',
                                  'Keep the field clean and remove badly damaged plant parts.',
                                  'Use healthy seeds or planting material and follow local '
                                  'crop-care advice.']},
 'Orange_Haunglongbing_Citrus_greening': {'display_name': 'Orange - Citrus Greening',
                                          'status': 'Disease Detected',
                                          'risk': 'High',
                                          'severity': 'High',
                                          'symptoms': ['Leaves may show uneven yellowing.',
                                                       'Veins may remain greener than surrounding '
                                                       'tissue.',
                                                       'Plant growth and fruit development may '
                                                       'decline.'],
                                          'treatment': ['Check the affected plant and nearby '
                                                        'plants for the same signs. Compare '
                                                        'leaves, stems and fruits before deciding '
                                                        'what treatment is needed.',
                                                        'There may be no spray that cures a plant '
                                                        'once a virus has infected it. Do not '
                                                        'spend money on a product that claims to '
                                                        'cure the virus without trusted local '
                                                        'advice.',
                                                        'Mark the affected plants and ask an '
                                                        'agriculture officer to confirm the '
                                                        'problem. Remove badly affected plants '
                                                        'only if local crop advice recommends it.',
                                                        'Check for insects that can spread the '
                                                        'disease, such as whiteflies or aphids, '
                                                        'and manage them using locally approved '
                                                        'methods.',
                                                        'Clean tools after working on affected '
                                                        'plants. Avoid moving from affected plants '
                                                        'to healthy plants without cleaning your '
                                                        'hands and tools.',
                                                        'Check the crop again over the next few '
                                                        'days. If the problem spreads or the plant '
                                                        'becomes worse, get advice from an '
                                                        'agriculture expert before applying '
                                                        'another treatment.'],
                                          'prevention': ['Check the crop often so you can notice '
                                                         'new spots, insects or changes early.',
                                                         'Remove fallen leaves and damaged plant '
                                                         'parts from the field; dispose of them '
                                                         'safely.',
                                                         'Keep enough space between plants and '
                                                         'manage crowded growth so air can move '
                                                         'through the crop.',
                                                         'Check plants regularly for insects that '
                                                         'may spread disease or damage leaves. Use '
                                                         'only locally approved control methods.',
                                                         'Use healthy seeds or planting material, '
                                                         'clean tools after use, and follow '
                                                         'crop-rotation advice suitable for your '
                                                         'area.']},
 'Orange_Healthy_Leaf': {'display_name': 'Orange - Healthy Leaf',
                         'status': 'Healthy',
                         'risk': 'Low',
                         'severity': 'None',
                         'symptoms': ['No major disease pattern detected.',
                                      'The image was classified as healthy.'],
                         'treatment': ['No disease treatment is needed based on this photo. Keep '
                                       'checking your orange plants because problems can appear '
                                       'later.',
                                       'Water the crop according to its needs and avoid keeping '
                                       'the soil too wet or too dry.',
                                       'Use balanced manure or fertilizer based on soil needs and '
                                       'local agriculture advice.',
                                       'If you notice new spots, wilting or unusual growth, take '
                                       'another clear photo and ask an agriculture expert.'],
                         'prevention': ['Check your orange plants often, including the underside '
                                        'of leaves.',
                                        'Water carefully and avoid keeping leaves wet for a long '
                                        'time.',
                                        'Keep the field clean and remove badly damaged plant '
                                        'parts.',
                                        'Use healthy seeds or planting material and follow local '
                                        'crop-care advice.']},
 'Peach_Bacterial_spot': {'display_name': 'Peach - Bacterial Spot',
                          'status': 'Disease Detected',
                          'risk': 'Medium',
                          'severity': 'Medium',
                          'symptoms': ['Small dark leaf spots may appear.',
                                       'Spots may enlarge or merge.',
                                       'Fruit spots or damaged areas may happen.'],
                          'treatment': ['Check the affected plant and nearby plants for the same '
                                        'signs. Compare leaves, stems and fruits before deciding '
                                        'what treatment is needed.',
                                        'Remove badly affected leaves or plant parts only when it '
                                        'can be done without spreading the problem. Put removed '
                                        'material in a bag or container; do not leave it beside '
                                        'healthy plants.',
                                        'Avoid working among wet plants, because water and '
                                        'handling can spread some bacterial problems.',
                                        'Water near the soil instead of splashing water onto '
                                        'leaves. Clean tools after use on affected plants.',
                                        'Ask a local agriculture officer to confirm the disease '
                                        'and advise whether any approved treatment is useful. Do '
                                        'not use a fungicide unless an expert confirms it is '
                                        'suitable.',
                                        'Check the crop again over the next few days. If the '
                                        'problem spreads or the plant becomes worse, get advice '
                                        'from an agriculture expert before applying another '
                                        'treatment.'],
                          'prevention': ['Check the crop often so you can notice new spots, '
                                         'insects or changes early.',
                                         'Remove fallen leaves and damaged plant parts from the '
                                         'field; dispose of them safely.',
                                         'Keep enough space between plants and manage crowded '
                                         'growth so air can move through the crop.',
                                         'Avoid splashing soil or water onto leaves. Water near '
                                         'the base of the plant when possible.',
                                         'Use healthy seeds or planting material, clean tools '
                                         'after use, and follow crop-rotation advice suitable for '
                                         'your area.']},
 'Peach_healthy': {'display_name': 'Peach - Healthy',
                   'status': 'Healthy',
                   'risk': 'Low',
                   'severity': 'None',
                   'symptoms': ['No major disease pattern detected.'],
                   'treatment': ['No disease treatment is needed based on this photo. Keep '
                                 'checking your peach plants because problems can appear later.',
                                 'Water the crop according to its needs and avoid keeping the soil '
                                 'too wet or too dry.',
                                 'Use balanced manure or fertilizer based on soil needs and local '
                                 'agriculture advice.',
                                 'If you notice new spots, wilting or unusual growth, take another '
                                 'clear photo and ask an agriculture expert.'],
                   'prevention': ['Check your peach plants often, including the underside of '
                                  'leaves.',
                                  'Water carefully and avoid keeping leaves wet for a long time.',
                                  'Keep the field clean and remove badly damaged plant parts.',
                                  'Use healthy seeds or planting material and follow local '
                                  'crop-care advice.']},
 'Pepper_bell_Bacterial_spot': {'display_name': 'Pepper Bell - Bacterial Spot',
                                'status': 'Disease Detected',
                                'risk': 'Medium',
                                'severity': 'Medium',
                                'symptoms': ['Small wet-looking spots may appear.',
                                             'Spots can become brown or dark.',
                                             'Leaves may develop damaged areas.'],
                                'treatment': ['Check the affected plant and nearby plants for the '
                                              'same signs. Compare leaves, stems and fruits before '
                                              'deciding what treatment is needed.',
                                              'Remove badly affected leaves or plant parts only '
                                              'when it can be done without spreading the problem. '
                                              'Put removed material in a bag or container; do not '
                                              'leave it beside healthy plants.',
                                              'Avoid working among wet plants, because water and '
                                              'handling can spread some bacterial problems.',
                                              'Water near the soil instead of splashing water onto '
                                              'leaves. Clean tools after use on affected plants.',
                                              'Ask a local agriculture officer to confirm the '
                                              'disease and advise whether any approved treatment '
                                              'is useful. Do not use a fungicide unless an expert '
                                              'confirms it is suitable.',
                                              'Check the crop again over the next few days. If the '
                                              'problem spreads or the plant becomes worse, get '
                                              'advice from an agriculture expert before applying '
                                              'another treatment.'],
                                'prevention': ['Check the crop often so you can notice new spots, '
                                               'insects or changes early.',
                                               'Remove fallen leaves and damaged plant parts from '
                                               'the field; dispose of them safely.',
                                               'Keep enough space between plants and manage '
                                               'crowded growth so air can move through the crop.',
                                               'Avoid splashing soil or water onto leaves. Water '
                                               'near the base of the plant when possible.',
                                               'Use healthy seeds or planting material, clean '
                                               'tools after use, and follow crop-rotation advice '
                                               'suitable for your area.']},
 'Pepper_bell_healthy': {'display_name': 'Pepper Bell - Healthy',
                         'status': 'Healthy',
                         'risk': 'Low',
                         'severity': 'None',
                         'symptoms': ['No major disease pattern detected.'],
                         'treatment': ['No disease treatment is needed based on this photo. Keep '
                                       'checking your pepper bell plants because problems can '
                                       'appear later.',
                                       'Water the crop according to its needs and avoid keeping '
                                       'the soil too wet or too dry.',
                                       'Use balanced manure or fertilizer based on soil needs and '
                                       'local agriculture advice.',
                                       'If you notice new spots, wilting or unusual growth, take '
                                       'another clear photo and ask an agriculture expert.'],
                         'prevention': ['Check your pepper bell plants often, including the '
                                        'underside of leaves.',
                                        'Water carefully and avoid keeping leaves wet for a long '
                                        'time.',
                                        'Keep the field clean and remove badly damaged plant '
                                        'parts.',
                                        'Use healthy seeds or planting material and follow local '
                                        'crop-care advice.']},
 'Potato_Early_blight': {'display_name': 'Potato - Early Blight',
                         'status': 'Disease Detected',
                         'risk': 'High',
                         'severity': 'High',
                         'symptoms': ['Dark circular leaf spots may appear.',
                                      'rings like a target can develop in spots or damaged areas.',
                                      'Older leaves are often affected first.'],
                         'treatment': ['Check the affected plant and nearby plants for the same '
                                       'signs. Compare leaves, stems and fruits before deciding '
                                       'what treatment is needed.',
                                       'Remove leaves, fruits or plant parts that are badly '
                                       'affected, if this is suitable for the crop. Keep them away '
                                       'from healthy plants and dispose of them safely according '
                                       'to local advice.',
                                       'Collect fallen infected leaves and damaged fruits from '
                                       'around the plants. Keep the field or orchard clean.',
                                       'Avoid watering over the leaves when possible. Water near '
                                       'the soil and allow wet leaves to dry.',
                                       'Ask a local agriculture officer to confirm the disease and '
                                       'recommend a treatment suitable for this crop and disease.',
                                       'If a fungicide is recommended, use only a product approved '
                                       'for this crop and disease. Follow the label for dose, '
                                       'mixing, timing, harvest waiting period and protective '
                                       'clothing. Never guess the dose or mix products unless the '
                                       'label allows it.',
                                       'Check the crop again over the next few days. If the '
                                       'problem spreads or the plant becomes worse, get advice '
                                       'from an agriculture expert before applying another '
                                       'treatment.'],
                         'prevention': ['Check the crop often so you can notice new spots, insects '
                                        'or changes early.',
                                        'Remove fallen leaves and damaged plant parts from the '
                                        'field; dispose of them safely.',
                                        'Keep enough space between plants and manage crowded '
                                        'growth so air can move through the crop.',
                                        'Avoid splashing soil or water onto leaves. Water near the '
                                        'base of the plant when possible.',
                                        'Use healthy seeds or planting material, clean tools after '
                                        'use, and follow crop-rotation advice suitable for your '
                                        'area.']},
 'Potato_Late_blight': {'display_name': 'Potato - Late Blight',
                        'status': 'Disease Detected',
                        'risk': 'High',
                        'severity': 'High',
                        'symptoms': ['Dark irregular leaf spots or damaged areas may appear.',
                                     'spots or damaged areas can spread rapidly under favorable '
                                     'conditions.',
                                     'Severe infection can destroy leaves.'],
                        'treatment': ['Check the affected plant and nearby plants for the same '
                                      'signs. Compare leaves, stems and fruits before deciding '
                                      'what treatment is needed.',
                                      'Remove leaves, fruits or plant parts that are badly '
                                      'affected, if this is suitable for the crop. Keep them away '
                                      'from healthy plants and dispose of them safely according to '
                                      'local advice.',
                                      'Collect fallen infected leaves and damaged fruits from '
                                      'around the plants. Keep the field or orchard clean.',
                                      'Avoid watering over the leaves when possible. Water near '
                                      'the soil and allow wet leaves to dry.',
                                      'Ask a local agriculture officer to confirm the disease and '
                                      'recommend a treatment suitable for this crop and disease.',
                                      'If a fungicide is recommended, use only a product approved '
                                      'for this crop and disease. Follow the label for dose, '
                                      'mixing, timing, harvest waiting period and protective '
                                      'clothing. Never guess the dose or mix products unless the '
                                      'label allows it.',
                                      'Check the crop again over the next few days. If the problem '
                                      'spreads or the plant becomes worse, get advice from an '
                                      'agriculture expert before applying another treatment.'],
                        'prevention': ['Check the crop often so you can notice new spots, insects '
                                       'or changes early.',
                                       'Remove fallen leaves and damaged plant parts from the '
                                       'field; dispose of them safely.',
                                       'Keep enough space between plants and manage crowded growth '
                                       'so air can move through the crop.',
                                       'Avoid splashing soil or water onto leaves. Water near the '
                                       'base of the plant when possible.',
                                       'Use healthy seeds or planting material, clean tools after '
                                       'use, and follow crop-rotation advice suitable for your '
                                       'area.']},
 'Potato_healthy': {'display_name': 'Potato - Healthy',
                    'status': 'Healthy',
                    'risk': 'Low',
                    'severity': 'None',
                    'symptoms': ['No major disease pattern detected.'],
                    'treatment': ['No disease treatment is needed based on this photo. Keep '
                                  'checking your potato plants because problems can appear later.',
                                  'Water the crop according to its needs and avoid keeping the '
                                  'soil too wet or too dry.',
                                  'Use balanced manure or fertilizer based on soil needs and local '
                                  'agriculture advice.',
                                  'If you notice new spots, wilting or unusual growth, take '
                                  'another clear photo and ask an agriculture expert.'],
                    'prevention': ['Check your potato plants often, including the underside of '
                                   'leaves.',
                                   'Water carefully and avoid keeping leaves wet for a long time.',
                                   'Keep the field clean and remove badly damaged plant parts.',
                                   'Use healthy seeds or planting material and follow local '
                                   'crop-care advice.']},
 'Rice_brown_spot': {'display_name': 'Rice - Brown Spot',
                     'status': 'Disease Detected',
                     'risk': 'Medium',
                     'severity': 'Medium',
                     'symptoms': ['Brown spots may appear on leaves.',
                                  'spots or damaged areas can enlarge over time.',
                                  'Severe infection can reduce healthy leaf area.'],
                     'treatment': ['Check the affected plant and nearby plants for the same signs. '
                                   'Compare leaves, stems and fruits before deciding what '
                                   'treatment is needed.',
                                   'Remove leaves, fruits or plant parts that are badly affected, '
                                   'if this is suitable for the crop. Keep them away from healthy '
                                   'plants and dispose of them safely according to local advice.',
                                   'Collect fallen infected leaves and damaged fruits from around '
                                   'the plants. Keep the field or orchard clean.',
                                   'Avoid watering over the leaves when possible. Water near the '
                                   'soil and allow wet leaves to dry.',
                                   'Ask a local agriculture officer to confirm the disease and '
                                   'recommend a treatment suitable for this crop and disease.',
                                   'If a fungicide is recommended, use only a product approved for '
                                   'this crop and disease. Follow the label for dose, mixing, '
                                   'timing, harvest waiting period and protective clothing. Never '
                                   'guess the dose or mix products unless the label allows it.',
                                   'Check the crop again over the next few days. If the problem '
                                   'spreads or the plant becomes worse, get advice from an '
                                   'agriculture expert before applying another treatment.'],
                     'prevention': ['Check the crop often so you can notice new spots, insects or '
                                    'changes early.',
                                    'Remove fallen leaves and damaged plant parts from the field; '
                                    'dispose of them safely.',
                                    'Keep enough space between plants and manage crowded growth so '
                                    'air can move through the crop.',
                                    'Avoid splashing soil or water onto leaves. Water near the '
                                    'base of the plant when possible.',
                                    'Use healthy seeds or planting material, clean tools after '
                                    'use, and follow crop-rotation advice suitable for your '
                                    'area.']},
 'Rice_healthy': {'display_name': 'Rice - Healthy',
                  'status': 'Healthy',
                  'risk': 'Low',
                  'severity': 'None',
                  'symptoms': ['No major disease pattern detected.'],
                  'treatment': ['No disease treatment is needed based on this photo. Keep checking '
                                'your rice plants because problems can appear later.',
                                'Water the crop according to its needs and avoid keeping the soil '
                                'too wet or too dry.',
                                'Use balanced manure or fertilizer based on soil needs and local '
                                'agriculture advice.',
                                'If you notice new spots, wilting or unusual growth, take another '
                                'clear photo and ask an agriculture expert.'],
                  'prevention': ['Check your rice plants often, including the underside of leaves.',
                                 'Water carefully and avoid keeping leaves wet for a long time.',
                                 'Keep the field clean and remove badly damaged plant parts.',
                                 'Use healthy seeds or planting material and follow local '
                                 'crop-care advice.']},
 'Rice_hispa': {'display_name': 'Rice - Hispa',
                'status': 'Disease / Pest Detected',
                'risk': 'Medium',
                'severity': 'Medium',
                'symptoms': ['Leaf surfaces may show scraped areas.',
                             'Leaves can develop damaged or whitish patches.',
                             'Plant growth may decline.'],
                'treatment': ['Check the affected plant and nearby plants for the same signs. '
                              'Compare leaves, stems and fruits before deciding what treatment is '
                              'needed.',
                              'Look on both sides of the leaves for insects, eggs, webbing or '
                              'fresh feeding damage.',
                              'If only a few leaves are affected, remove the insects by hand where '
                              'practical and safe. Do not damage healthy parts of the plant.',
                              'Ask a local agriculture officer to identify the pest and recommend '
                              'a suitable control method for this crop and growth stage.',
                              'If a pesticide is recommended, use only a product approved for this '
                              'crop and pest. Follow the label dose, waiting period and safety '
                              'instructions. Wear the protective equipment listed on the label.',
                              'Check the crop again over the next few days. If the problem spreads '
                              'or the plant becomes worse, get advice from an agriculture expert '
                              'before applying another treatment.'],
                'prevention': ['Check the crop often so you can notice new spots, insects or '
                               'changes early.',
                               'Remove fallen leaves and damaged plant parts from the field; '
                               'dispose of them safely.',
                               'Keep enough space between plants and manage crowded growth so air '
                               'can move through the crop.',
                               'Check plants regularly for insects that may spread disease or '
                               'damage leaves. Use only locally approved control methods.',
                               'Use healthy seeds or planting material, clean tools after use, and '
                               'follow crop-rotation advice suitable for your area.']},
 'Rice_leaf_blast': {'display_name': 'Rice - Leaf Blast',
                     'status': 'Disease Detected',
                     'risk': 'High',
                     'severity': 'High',
                     'symptoms': ['long, narrow, pointed spots or damaged areas may appear.',
                                  'spots or damaged areas can develop gray centers.',
                                  'Severe infection can damage leaves.'],
                     'treatment': ['Check the affected plant and nearby plants for the same signs. '
                                   'Compare leaves, stems and fruits before deciding what '
                                   'treatment is needed.',
                                   'Remove leaves, fruits or plant parts that are badly affected, '
                                   'if this is suitable for the crop. Keep them away from healthy '
                                   'plants and dispose of them safely according to local advice.',
                                   'Collect fallen infected leaves and damaged fruits from around '
                                   'the plants. Keep the field or orchard clean.',
                                   'Avoid watering over the leaves when possible. Water near the '
                                   'soil and allow wet leaves to dry.',
                                   'Ask a local agriculture officer to confirm the disease and '
                                   'recommend a treatment suitable for this crop and disease.',
                                   'If a fungicide is recommended, use only a product approved for '
                                   'this crop and disease. Follow the label for dose, mixing, '
                                   'timing, harvest waiting period and protective clothing. Never '
                                   'guess the dose or mix products unless the label allows it.',
                                   'Check the crop again over the next few days. If the problem '
                                   'spreads or the plant becomes worse, get advice from an '
                                   'agriculture expert before applying another treatment.'],
                     'prevention': ['Check the crop often so you can notice new spots, insects or '
                                    'changes early.',
                                    'Remove fallen leaves and damaged plant parts from the field; '
                                    'dispose of them safely.',
                                    'Keep enough space between plants and manage crowded growth so '
                                    'air can move through the crop.',
                                    'Avoid splashing soil or water onto leaves. Water near the '
                                    'base of the plant when possible.',
                                    'Use healthy seeds or planting material, clean tools after '
                                    'use, and follow crop-rotation advice suitable for your '
                                    'area.']},
 'Rice_neck_blast': {'display_name': 'Rice - Neck Blast',
                     'status': 'Disease Detected',
                     'risk': 'High',
                     'severity': 'High',
                     'symptoms': ['Dark spots or damaged areas can develop around the neck of the '
                                  'grain head.',
                                  'grain heads may fail to fill normally.',
                                  'Yield can be reduced.'],
                     'treatment': ['Check the affected plant and nearby plants for the same signs. '
                                   'Compare leaves, stems and fruits before deciding what '
                                   'treatment is needed.',
                                   'Remove leaves, fruits or plant parts that are badly affected, '
                                   'if this is suitable for the crop. Keep them away from healthy '
                                   'plants and dispose of them safely according to local advice.',
                                   'Collect fallen infected leaves and damaged fruits from around '
                                   'the plants. Keep the field or orchard clean.',
                                   'Avoid watering over the leaves when possible. Water near the '
                                   'soil and allow wet leaves to dry.',
                                   'Ask a local agriculture officer to confirm the disease and '
                                   'recommend a treatment suitable for this crop and disease.',
                                   'If a fungicide is recommended, use only a product approved for '
                                   'this crop and disease. Follow the label for dose, mixing, '
                                   'timing, harvest waiting period and protective clothing. Never '
                                   'guess the dose or mix products unless the label allows it.',
                                   'Check the crop again over the next few days. If the problem '
                                   'spreads or the plant becomes worse, get advice from an '
                                   'agriculture expert before applying another treatment.'],
                     'prevention': ['Check the crop often so you can notice new spots, insects or '
                                    'changes early.',
                                    'Remove fallen leaves and damaged plant parts from the field; '
                                    'dispose of them safely.',
                                    'Keep enough space between plants and manage crowded growth so '
                                    'air can move through the crop.',
                                    'Avoid splashing soil or water onto leaves. Water near the '
                                    'base of the plant when possible.',
                                    'Use healthy seeds or planting material, clean tools after '
                                    'use, and follow crop-rotation advice suitable for your '
                                    'area.']},
 'Soybean_bacterial_blight': {'display_name': 'Soybean - Bacterial Blight',
                              'status': 'Disease Detected',
                              'risk': 'Medium',
                              'severity': 'Medium',
                              'symptoms': ['Small wet-looking leaf spots may appear.',
                                           'Spots can become brown.',
                                           'Leaves may develop irregular spots or damaged areas.'],
                              'treatment': ['Check the affected plant and nearby plants for the '
                                            'same signs. Compare leaves, stems and fruits before '
                                            'deciding what treatment is needed.',
                                            'Remove badly affected leaves or plant parts only when '
                                            'it can be done without spreading the problem. Put '
                                            'removed material in a bag or container; do not leave '
                                            'it beside healthy plants.',
                                            'Avoid working among wet plants, because water and '
                                            'handling can spread some bacterial problems.',
                                            'Water near the soil instead of splashing water onto '
                                            'leaves. Clean tools after use on affected plants.',
                                            'Ask a local agriculture officer to confirm the '
                                            'disease and advise whether any approved treatment is '
                                            'useful. Do not use a fungicide unless an expert '
                                            'confirms it is suitable.',
                                            'Check the crop again over the next few days. If the '
                                            'problem spreads or the plant becomes worse, get '
                                            'advice from an agriculture expert before applying '
                                            'another treatment.'],
                              'prevention': ['Check the crop often so you can notice new spots, '
                                             'insects or changes early.',
                                             'Remove fallen leaves and damaged plant parts from '
                                             'the field; dispose of them safely.',
                                             'Keep enough space between plants and manage crowded '
                                             'growth so air can move through the crop.',
                                             'Avoid splashing soil or water onto leaves. Water '
                                             'near the base of the plant when possible.',
                                             'Use healthy seeds or planting material, clean tools '
                                             'after use, and follow crop-rotation advice suitable '
                                             'for your area.']},
 'Soybean_caterpillar': {'display_name': 'Soybean - Caterpillar',
                         'status': 'Pest Detected',
                         'risk': 'Medium',
                         'severity': 'Medium',
                         'symptoms': ['Leaves may show chewing damage.',
                                      'Leaf area can be reduced.',
                                      'Severe infestation can weaken plants.'],
                         'treatment': ['Check the affected plant and nearby plants for the same '
                                       'signs. Compare leaves, stems and fruits before deciding '
                                       'what treatment is needed.',
                                       'Look on both sides of the leaves for insects, eggs, '
                                       'webbing or fresh feeding damage.',
                                       'If only a few leaves are affected, remove the insects by '
                                       'hand where practical and safe. Do not damage healthy parts '
                                       'of the plant.',
                                       'Ask a local agriculture officer to identify the pest and '
                                       'recommend a suitable control method for this crop and '
                                       'growth stage.',
                                       'If a pesticide is recommended, use only a product approved '
                                       'for this crop and pest. Follow the label dose, waiting '
                                       'period and safety instructions. Wear the protective '
                                       'equipment listed on the label.',
                                       'Check the crop again over the next few days. If the '
                                       'problem spreads or the plant becomes worse, get advice '
                                       'from an agriculture expert before applying another '
                                       'treatment.'],
                         'prevention': ['Check the crop often so you can notice new spots, insects '
                                        'or changes early.',
                                        'Remove fallen leaves and damaged plant parts from the '
                                        'field; dispose of them safely.',
                                        'Keep enough space between plants and manage crowded '
                                        'growth so air can move through the crop.',
                                        'Check plants regularly for insects that may spread '
                                        'disease or damage leaves. Use only locally approved '
                                        'control methods.',
                                        'Use healthy seeds or planting material, clean tools after '
                                        'use, and follow crop-rotation advice suitable for your '
                                        'area.']},
 'Soybean_diabrotica_speciosa': {'display_name': 'Soybean - Diabrotica Speciosa',
                                 'status': 'Pest Detected',
                                 'risk': 'Medium',
                                 'severity': 'Medium',
                                 'symptoms': ['Leaf feeding damage may be visible.',
                                              'Irregular holes may appear in leaves.'],
                                 'treatment': ['Check the affected plant and nearby plants for the '
                                               'same signs. Compare leaves, stems and fruits '
                                               'before deciding what treatment is needed.',
                                               'Look on both sides of the leaves for insects, '
                                               'eggs, webbing or fresh feeding damage.',
                                               'If only a few leaves are affected, remove the '
                                               'insects by hand where practical and safe. Do not '
                                               'damage healthy parts of the plant.',
                                               'Ask a local agriculture officer to identify the '
                                               'pest and recommend a suitable control method for '
                                               'this crop and growth stage.',
                                               'If a pesticide is recommended, use only a product '
                                               'approved for this crop and pest. Follow the label '
                                               'dose, waiting period and safety instructions. Wear '
                                               'the protective equipment listed on the label.',
                                               'Check the crop again over the next few days. If '
                                               'the problem spreads or the plant becomes worse, '
                                               'get advice from an agriculture expert before '
                                               'applying another treatment.'],
                                 'prevention': ['Check the crop often so you can notice new spots, '
                                                'insects or changes early.',
                                                'Remove fallen leaves and damaged plant parts from '
                                                'the field; dispose of them safely.',
                                                'Keep enough space between plants and manage '
                                                'crowded growth so air can move through the crop.',
                                                'Check plants regularly for insects that may '
                                                'spread disease or damage leaves. Use only locally '
                                                'approved control methods.',
                                                'Use healthy seeds or planting material, clean '
                                                'tools after use, and follow crop-rotation advice '
                                                'suitable for your area.']},
 'Soybean_downy_mildew': {'display_name': 'Soybean - Downy Mildew',
                          'status': 'Disease Detected',
                          'risk': 'Medium',
                          'severity': 'Medium',
                          'symptoms': ['Pale or yellow areas may appear on leaves.',
                                       'soft, fuzzy growth may occur under suitable conditions.',
                                       'Leaves may become weakened.'],
                          'treatment': ['Check the affected plant and nearby plants for the same '
                                        'signs. Compare leaves, stems and fruits before deciding '
                                        'what treatment is needed.',
                                        'Remove leaves, fruits or plant parts that are badly '
                                        'affected, if this is suitable for the crop. Keep them '
                                        'away from healthy plants and dispose of them safely '
                                        'according to local advice.',
                                        'Collect fallen infected leaves and damaged fruits from '
                                        'around the plants. Keep the field or orchard clean.',
                                        'Avoid watering over the leaves when possible. Water near '
                                        'the soil and allow wet leaves to dry.',
                                        'Ask a local agriculture officer to confirm the disease '
                                        'and recommend a treatment suitable for this crop and '
                                        'disease.',
                                        'If a fungicide is recommended, use only a product '
                                        'approved for this crop and disease. Follow the label for '
                                        'dose, mixing, timing, harvest waiting period and '
                                        'protective clothing. Never guess the dose or mix products '
                                        'unless the label allows it.',
                                        'Check the crop again over the next few days. If the '
                                        'problem spreads or the plant becomes worse, get advice '
                                        'from an agriculture expert before applying another '
                                        'treatment.'],
                          'prevention': ['Check the crop often so you can notice new spots, '
                                         'insects or changes early.',
                                         'Remove fallen leaves and damaged plant parts from the '
                                         'field; dispose of them safely.',
                                         'Keep enough space between plants and manage crowded '
                                         'growth so air can move through the crop.',
                                         'Avoid splashing soil or water onto leaves. Water near '
                                         'the base of the plant when possible.',
                                         'Use healthy seeds or planting material, clean tools '
                                         'after use, and follow crop-rotation advice suitable for '
                                         'your area.']},
 'Soybean_healthy': {'display_name': 'Soybean - Healthy',
                     'status': 'Healthy',
                     'risk': 'Low',
                     'severity': 'None',
                     'symptoms': ['No major disease pattern detected.'],
                     'treatment': ['No disease treatment is needed based on this photo. Keep '
                                   'checking your soybean plants because problems can appear '
                                   'later.',
                                   'Water the crop according to its needs and avoid keeping the '
                                   'soil too wet or too dry.',
                                   'Use balanced manure or fertilizer based on soil needs and '
                                   'local agriculture advice.',
                                   'If you notice new spots, wilting or unusual growth, take '
                                   'another clear photo and ask an agriculture expert.'],
                     'prevention': ['Check your soybean plants often, including the underside of '
                                    'leaves.',
                                    'Water carefully and avoid keeping leaves wet for a long time.',
                                    'Keep the field clean and remove badly damaged plant parts.',
                                    'Use healthy seeds or planting material and follow local '
                                    'crop-care advice.']},
 'Soybean_mosaic_virus': {'display_name': 'Soybean - Mosaic Virus',
                          'status': 'Disease Detected',
                          'risk': 'High',
                          'severity': 'High',
                          'symptoms': ['patchy leaf patterns may appear.',
                                       'Leaves can become twisted or misshapen.',
                                       'Plant growth may be reduced.'],
                          'treatment': ['Check the affected plant and nearby plants for the same '
                                        'signs. Compare leaves, stems and fruits before deciding '
                                        'what treatment is needed.',
                                        'There may be no spray that cures a plant once a virus has '
                                        'infected it. Do not spend money on a product that claims '
                                        'to cure the virus without trusted local advice.',
                                        'Mark the affected plants and ask an agriculture officer '
                                        'to confirm the problem. Remove badly affected plants only '
                                        'if local crop advice recommends it.',
                                        'Check for insects that can spread the disease, such as '
                                        'whiteflies or aphids, and manage them using locally '
                                        'approved methods.',
                                        'Clean tools after working on affected plants. Avoid '
                                        'moving from affected plants to healthy plants without '
                                        'cleaning your hands and tools.',
                                        'Check the crop again over the next few days. If the '
                                        'problem spreads or the plant becomes worse, get advice '
                                        'from an agriculture expert before applying another '
                                        'treatment.'],
                          'prevention': ['Check the crop often so you can notice new spots, '
                                         'insects or changes early.',
                                         'Remove fallen leaves and damaged plant parts from the '
                                         'field; dispose of them safely.',
                                         'Keep enough space between plants and manage crowded '
                                         'growth so air can move through the crop.',
                                         'Check plants regularly for insects that may spread '
                                         'disease or damage leaves. Use only locally approved '
                                         'control methods.',
                                         'Use healthy seeds or planting material, clean tools '
                                         'after use, and follow crop-rotation advice suitable for '
                                         'your area.']},
 'Soybean_powdery_mildew': {'display_name': 'Soybean - Powdery Mildew',
                            'status': 'Disease Detected',
                            'risk': 'Medium',
                            'severity': 'Medium',
                            'symptoms': ['White white powder-like coating may appear.',
                                         'Leaf surfaces may become covered by fungal growth.'],
                            'treatment': ['Check the affected plant and nearby plants for the same '
                                          'signs. Compare leaves, stems and fruits before deciding '
                                          'what treatment is needed.',
                                          'Remove leaves, fruits or plant parts that are badly '
                                          'affected, if this is suitable for the crop. Keep them '
                                          'away from healthy plants and dispose of them safely '
                                          'according to local advice.',
                                          'Collect fallen infected leaves and damaged fruits from '
                                          'around the plants. Keep the field or orchard clean.',
                                          'Avoid watering over the leaves when possible. Water '
                                          'near the soil and allow wet leaves to dry.',
                                          'Ask a local agriculture officer to confirm the disease '
                                          'and recommend a treatment suitable for this crop and '
                                          'disease.',
                                          'If a fungicide is recommended, use only a product '
                                          'approved for this crop and disease. Follow the label '
                                          'for dose, mixing, timing, harvest waiting period and '
                                          'protective clothing. Never guess the dose or mix '
                                          'products unless the label allows it.',
                                          'Check the crop again over the next few days. If the '
                                          'problem spreads or the plant becomes worse, get advice '
                                          'from an agriculture expert before applying another '
                                          'treatment.'],
                            'prevention': ['Check the crop often so you can notice new spots, '
                                           'insects or changes early.',
                                           'Remove fallen leaves and damaged plant parts from the '
                                           'field; dispose of them safely.',
                                           'Keep enough space between plants and manage crowded '
                                           'growth so air can move through the crop.',
                                           'Avoid splashing soil or water onto leaves. Water near '
                                           'the base of the plant when possible.',
                                           'Use healthy seeds or planting material, clean tools '
                                           'after use, and follow crop-rotation advice suitable '
                                           'for your area.']},
 'Soybean_rust': {'display_name': 'Soybean - Rust',
                  'status': 'Disease Detected',
                  'risk': 'High',
                  'severity': 'High',
                  'symptoms': ['Small orange-brown spots may appear.',
                               'spots or damaged areas can increase in number.',
                               'Severe infection can cause leaf loss.'],
                  'treatment': ['Check the affected plant and nearby plants for the same signs. '
                                'Compare leaves, stems and fruits before deciding what treatment '
                                'is needed.',
                                'Remove leaves, fruits or plant parts that are badly affected, if '
                                'this is suitable for the crop. Keep them away from healthy plants '
                                'and dispose of them safely according to local advice.',
                                'Collect fallen infected leaves and damaged fruits from around the '
                                'plants. Keep the field or orchard clean.',
                                'Avoid watering over the leaves when possible. Water near the soil '
                                'and allow wet leaves to dry.',
                                'Ask a local agriculture officer to confirm the disease and '
                                'recommend a treatment suitable for this crop and disease.',
                                'If a fungicide is recommended, use only a product approved for '
                                'this crop and disease. Follow the label for dose, mixing, timing, '
                                'harvest waiting period and protective clothing. Never guess the '
                                'dose or mix products unless the label allows it.',
                                'Check the crop again over the next few days. If the problem '
                                'spreads or the plant becomes worse, get advice from an '
                                'agriculture expert before applying another treatment.'],
                  'prevention': ['Check the crop often so you can notice new spots, insects or '
                                 'changes early.',
                                 'Remove fallen leaves and damaged plant parts from the field; '
                                 'dispose of them safely.',
                                 'Keep enough space between plants and manage crowded growth so '
                                 'air can move through the crop.',
                                 'Avoid splashing soil or water onto leaves. Water near the base '
                                 'of the plant when possible.',
                                 'Use healthy seeds or planting material, clean tools after use, '
                                 'and follow crop-rotation advice suitable for your area.']},
 'Soybean_southern_blight': {'display_name': 'Soybean - Southern Blight',
                             'status': 'Disease Detected',
                             'risk': 'High',
                             'severity': 'High',
                             'symptoms': ['Plant tissue may wilt.',
                                          'Lower stems can develop spots or damaged areas.',
                                          'Plants may weaken or die.'],
                             'treatment': ['Check the affected plant and nearby plants for the '
                                           'same signs. Compare leaves, stems and fruits before '
                                           'deciding what treatment is needed.',
                                           'Remove leaves, fruits or plant parts that are badly '
                                           'affected, if this is suitable for the crop. Keep them '
                                           'away from healthy plants and dispose of them safely '
                                           'according to local advice.',
                                           'Collect fallen infected leaves and damaged fruits from '
                                           'around the plants. Keep the field or orchard clean.',
                                           'Avoid watering over the leaves when possible. Water '
                                           'near the soil and allow wet leaves to dry.',
                                           'Ask a local agriculture officer to confirm the disease '
                                           'and recommend a treatment suitable for this crop and '
                                           'disease.',
                                           'If a fungicide is recommended, use only a product '
                                           'approved for this crop and disease. Follow the label '
                                           'for dose, mixing, timing, harvest waiting period and '
                                           'protective clothing. Never guess the dose or mix '
                                           'products unless the label allows it.',
                                           'Check the crop again over the next few days. If the '
                                           'problem spreads or the plant becomes worse, get advice '
                                           'from an agriculture expert before applying another '
                                           'treatment.'],
                             'prevention': ['Check the crop often so you can notice new spots, '
                                            'insects or changes early.',
                                            'Remove fallen leaves and damaged plant parts from the '
                                            'field; dispose of them safely.',
                                            'Keep enough space between plants and manage crowded '
                                            'growth so air can move through the crop.',
                                            'Avoid splashing soil or water onto leaves. Water near '
                                            'the base of the plant when possible.',
                                            'Use healthy seeds or planting material, clean tools '
                                            'after use, and follow crop-rotation advice suitable '
                                            'for your area.']},
 'Strawberry_Leaf_scorch': {'display_name': 'Strawberry - Leaf Scorch',
                            'status': 'Disease Detected',
                            'risk': 'Medium',
                            'severity': 'Medium',
                            'symptoms': ['Dark spots may appear on leaves.',
                                         'Leaf tissue may dry or scorch.',
                                         'Severe infection may reduce leaf area.'],
                            'treatment': ['Check the affected plant and nearby plants for the same '
                                          'signs. Compare leaves, stems and fruits before deciding '
                                          'what treatment is needed.',
                                          'Remove leaves, fruits or plant parts that are badly '
                                          'affected, if this is suitable for the crop. Keep them '
                                          'away from healthy plants and dispose of them safely '
                                          'according to local advice.',
                                          'Collect fallen infected leaves and damaged fruits from '
                                          'around the plants. Keep the field or orchard clean.',
                                          'Avoid watering over the leaves when possible. Water '
                                          'near the soil and allow wet leaves to dry.',
                                          'Ask a local agriculture officer to confirm the disease '
                                          'and recommend a treatment suitable for this crop and '
                                          'disease.',
                                          'If a fungicide is recommended, use only a product '
                                          'approved for this crop and disease. Follow the label '
                                          'for dose, mixing, timing, harvest waiting period and '
                                          'protective clothing. Never guess the dose or mix '
                                          'products unless the label allows it.',
                                          'Check the crop again over the next few days. If the '
                                          'problem spreads or the plant becomes worse, get advice '
                                          'from an agriculture expert before applying another '
                                          'treatment.'],
                            'prevention': ['Check the crop often so you can notice new spots, '
                                           'insects or changes early.',
                                           'Remove fallen leaves and damaged plant parts from the '
                                           'field; dispose of them safely.',
                                           'Keep enough space between plants and manage crowded '
                                           'growth so air can move through the crop.',
                                           'Avoid splashing soil or water onto leaves. Water near '
                                           'the base of the plant when possible.',
                                           'Use healthy seeds or planting material, clean tools '
                                           'after use, and follow crop-rotation advice suitable '
                                           'for your area.']},
 'Strawberry_healthy': {'display_name': 'Strawberry - Healthy',
                        'status': 'Healthy',
                        'risk': 'Low',
                        'severity': 'None',
                        'symptoms': ['No major disease pattern detected.'],
                        'treatment': ['No disease treatment is needed based on this photo. Keep '
                                      'checking your strawberry plants because problems can appear '
                                      'later.',
                                      'Water the crop according to its needs and avoid keeping the '
                                      'soil too wet or too dry.',
                                      'Use balanced manure or fertilizer based on soil needs and '
                                      'local agriculture advice.',
                                      'If you notice new spots, wilting or unusual growth, take '
                                      'another clear photo and ask an agriculture expert.'],
                        'prevention': ['Check your strawberry plants often, including the '
                                       'underside of leaves.',
                                       'Water carefully and avoid keeping leaves wet for a long '
                                       'time.',
                                       'Keep the field clean and remove badly damaged plant parts.',
                                       'Use healthy seeds or planting material and follow local '
                                       'crop-care advice.']},
 'Tomato_Bacterial_spot': {'display_name': 'Tomato - Bacterial Spot',
                           'status': 'Disease Detected',
                           'risk': 'High',
                           'severity': 'High',
                           'symptoms': ['Small dark spots may appear on leaves.',
                                        'Spots can enlarge.',
                                        'Fruit may develop spots or damaged areas.'],
                           'treatment': ['Check the affected plant and nearby plants for the same '
                                         'signs. Compare leaves, stems and fruits before deciding '
                                         'what treatment is needed.',
                                         'Remove badly affected leaves or plant parts only when it '
                                         'can be done without spreading the problem. Put removed '
                                         'material in a bag or container; do not leave it beside '
                                         'healthy plants.',
                                         'Avoid working among wet plants, because water and '
                                         'handling can spread some bacterial problems.',
                                         'Water near the soil instead of splashing water onto '
                                         'leaves. Clean tools after use on affected plants.',
                                         'Ask a local agriculture officer to confirm the disease '
                                         'and advise whether any approved treatment is useful. Do '
                                         'not use a fungicide unless an expert confirms it is '
                                         'suitable.',
                                         'Check the crop again over the next few days. If the '
                                         'problem spreads or the plant becomes worse, get advice '
                                         'from an agriculture expert before applying another '
                                         'treatment.'],
                           'prevention': ['Check the crop often so you can notice new spots, '
                                          'insects or changes early.',
                                          'Remove fallen leaves and damaged plant parts from the '
                                          'field; dispose of them safely.',
                                          'Keep enough space between plants and manage crowded '
                                          'growth so air can move through the crop.',
                                          'Avoid splashing soil or water onto leaves. Water near '
                                          'the base of the plant when possible.',
                                          'Use healthy seeds or planting material, clean tools '
                                          'after use, and follow crop-rotation advice suitable for '
                                          'your area.']},
 'Tomato_Early_blight': {'display_name': 'Tomato - Early Blight',
                         'status': 'Disease Detected',
                         'risk': 'High',
                         'severity': 'High',
                         'symptoms': ['Dark circular spots may appear.',
                                      'rings like a target may appear.',
                                      'Older leaves are often affected first.'],
                         'treatment': ['Check the affected plant and nearby plants for the same '
                                       'signs. Compare leaves, stems and fruits before deciding '
                                       'what treatment is needed.',
                                       'Remove leaves, fruits or plant parts that are badly '
                                       'affected, if this is suitable for the crop. Keep them away '
                                       'from healthy plants and dispose of them safely according '
                                       'to local advice.',
                                       'Collect fallen infected leaves and damaged fruits from '
                                       'around the plants. Keep the field or orchard clean.',
                                       'Avoid watering over the leaves when possible. Water near '
                                       'the soil and allow wet leaves to dry.',
                                       'Ask a local agriculture officer to confirm the disease and '
                                       'recommend a treatment suitable for this crop and disease.',
                                       'If a fungicide is recommended, use only a product approved '
                                       'for this crop and disease. Follow the label for dose, '
                                       'mixing, timing, harvest waiting period and protective '
                                       'clothing. Never guess the dose or mix products unless the '
                                       'label allows it.',
                                       'Check the crop again over the next few days. If the '
                                       'problem spreads or the plant becomes worse, get advice '
                                       'from an agriculture expert before applying another '
                                       'treatment.'],
                         'prevention': ['Check the crop often so you can notice new spots, insects '
                                        'or changes early.',
                                        'Remove fallen leaves and damaged plant parts from the '
                                        'field; dispose of them safely.',
                                        'Keep enough space between plants and manage crowded '
                                        'growth so air can move through the crop.',
                                        'Avoid splashing soil or water onto leaves. Water near the '
                                        'base of the plant when possible.',
                                        'Use healthy seeds or planting material, clean tools after '
                                        'use, and follow crop-rotation advice suitable for your '
                                        'area.']},
 'Tomato_Late_blight': {'display_name': 'Tomato - Late Blight',
                        'status': 'Disease Detected',
                        'risk': 'High',
                        'severity': 'High',
                        'symptoms': ['Dark irregular spots or damaged areas may appear.',
                                     'spots or damaged areas can spread rapidly.',
                                     'Severe infection can damage leaves and fruit.'],
                        'treatment': ['Check the affected plant and nearby plants for the same '
                                      'signs. Compare leaves, stems and fruits before deciding '
                                      'what treatment is needed.',
                                      'Remove leaves, fruits or plant parts that are badly '
                                      'affected, if this is suitable for the crop. Keep them away '
                                      'from healthy plants and dispose of them safely according to '
                                      'local advice.',
                                      'Collect fallen infected leaves and damaged fruits from '
                                      'around the plants. Keep the field or orchard clean.',
                                      'Avoid watering over the leaves when possible. Water near '
                                      'the soil and allow wet leaves to dry.',
                                      'Ask a local agriculture officer to confirm the disease and '
                                      'recommend a treatment suitable for this crop and disease.',
                                      'If a fungicide is recommended, use only a product approved '
                                      'for this crop and disease. Follow the label for dose, '
                                      'mixing, timing, harvest waiting period and protective '
                                      'clothing. Never guess the dose or mix products unless the '
                                      'label allows it.',
                                      'Check the crop again over the next few days. If the problem '
                                      'spreads or the plant becomes worse, get advice from an '
                                      'agriculture expert before applying another treatment.'],
                        'prevention': ['Check the crop often so you can notice new spots, insects '
                                       'or changes early.',
                                       'Remove fallen leaves and damaged plant parts from the '
                                       'field; dispose of them safely.',
                                       'Keep enough space between plants and manage crowded growth '
                                       'so air can move through the crop.',
                                       'Avoid splashing soil or water onto leaves. Water near the '
                                       'base of the plant when possible.',
                                       'Use healthy seeds or planting material, clean tools after '
                                       'use, and follow crop-rotation advice suitable for your '
                                       'area.']},
 'Tomato_Leaf_Mold': {'display_name': 'Tomato - Leaf Mold',
                      'status': 'Disease Detected',
                      'risk': 'Medium',
                      'severity': 'Medium',
                      'symptoms': ['Yellow patches may appear on upper leaf surfaces.',
                                   'Mold growth may occur underneath leaves.',
                                   'Leaves may dry under severe infection.'],
                      'treatment': ['Check the affected plant and nearby plants for the same '
                                    'signs. Compare leaves, stems and fruits before deciding what '
                                    'treatment is needed.',
                                    'Remove leaves, fruits or plant parts that are badly affected, '
                                    'if this is suitable for the crop. Keep them away from healthy '
                                    'plants and dispose of them safely according to local advice.',
                                    'Collect fallen infected leaves and damaged fruits from around '
                                    'the plants. Keep the field or orchard clean.',
                                    'Avoid watering over the leaves when possible. Water near the '
                                    'soil and allow wet leaves to dry.',
                                    'Ask a local agriculture officer to confirm the disease and '
                                    'recommend a treatment suitable for this crop and disease.',
                                    'If a fungicide is recommended, use only a product approved '
                                    'for this crop and disease. Follow the label for dose, mixing, '
                                    'timing, harvest waiting period and protective clothing. Never '
                                    'guess the dose or mix products unless the label allows it.',
                                    'Check the crop again over the next few days. If the problem '
                                    'spreads or the plant becomes worse, get advice from an '
                                    'agriculture expert before applying another treatment.'],
                      'prevention': ['Check the crop often so you can notice new spots, insects or '
                                     'changes early.',
                                     'Remove fallen leaves and damaged plant parts from the field; '
                                     'dispose of them safely.',
                                     'Keep enough space between plants and manage crowded growth '
                                     'so air can move through the crop.',
                                     'Avoid splashing soil or water onto leaves. Water near the '
                                     'base of the plant when possible.',
                                     'Use healthy seeds or planting material, clean tools after '
                                     'use, and follow crop-rotation advice suitable for your '
                                     'area.']},
 'Tomato_Septoria_leaf_spot': {'display_name': 'Tomato - Septoria Leaf Spot',
                               'status': 'Disease Detected',
                               'risk': 'Medium',
                               'severity': 'Medium',
                               'symptoms': ['Small circular spots may appear.',
                                            'Spots can contain darker centers.',
                                            'Older leaves may be affected first.'],
                               'treatment': ['Check the affected plant and nearby plants for the '
                                             'same signs. Compare leaves, stems and fruits before '
                                             'deciding what treatment is needed.',
                                             'Remove leaves, fruits or plant parts that are badly '
                                             'affected, if this is suitable for the crop. Keep '
                                             'them away from healthy plants and dispose of them '
                                             'safely according to local advice.',
                                             'Collect fallen infected leaves and damaged fruits '
                                             'from around the plants. Keep the field or orchard '
                                             'clean.',
                                             'Avoid watering over the leaves when possible. Water '
                                             'near the soil and allow wet leaves to dry.',
                                             'Ask a local agriculture officer to confirm the '
                                             'disease and recommend a treatment suitable for this '
                                             'crop and disease.',
                                             'If a fungicide is recommended, use only a product '
                                             'approved for this crop and disease. Follow the label '
                                             'for dose, mixing, timing, harvest waiting period and '
                                             'protective clothing. Never guess the dose or mix '
                                             'products unless the label allows it.',
                                             'Check the crop again over the next few days. If the '
                                             'problem spreads or the plant becomes worse, get '
                                             'advice from an agriculture expert before applying '
                                             'another treatment.'],
                               'prevention': ['Check the crop often so you can notice new spots, '
                                              'insects or changes early.',
                                              'Remove fallen leaves and damaged plant parts from '
                                              'the field; dispose of them safely.',
                                              'Keep enough space between plants and manage crowded '
                                              'growth so air can move through the crop.',
                                              'Avoid splashing soil or water onto leaves. Water '
                                              'near the base of the plant when possible.',
                                              'Use healthy seeds or planting material, clean tools '
                                              'after use, and follow crop-rotation advice suitable '
                                              'for your area.']},
 'Tomato_Spider_mites_Two-spotted_spider_mite': {'display_name': 'Tomato - Two-Spotted Spider '
                                                                 'Mites',
                                                 'status': 'Pest Detected',
                                                 'risk': 'Medium',
                                                 'severity': 'Medium',
                                                 'symptoms': ['Fine stippling may appear on '
                                                              'leaves.',
                                                              'Leaves may become yellow or '
                                                              'bronzed.',
                                                              'Fine webbing may occur under heavy '
                                                              'infestation.'],
                                                 'treatment': ['Check the affected plant and '
                                                               'nearby plants for the same signs. '
                                                               'Compare leaves, stems and fruits '
                                                               'before deciding what treatment is '
                                                               'needed.',
                                                               'Look on both sides of the leaves '
                                                               'for insects, eggs, webbing or '
                                                               'fresh feeding damage.',
                                                               'If only a few leaves are affected, '
                                                               'remove the insects by hand where '
                                                               'practical and safe. Do not damage '
                                                               'healthy parts of the plant.',
                                                               'Ask a local agriculture officer to '
                                                               'identify the pest and recommend a '
                                                               'suitable control method for this '
                                                               'crop and growth stage.',
                                                               'If a pesticide is recommended, use '
                                                               'only a product approved for this '
                                                               'crop and pest. Follow the label '
                                                               'dose, waiting period and safety '
                                                               'instructions. Wear the protective '
                                                               'equipment listed on the label.',
                                                               'Check the crop again over the next '
                                                               'few days. If the problem spreads '
                                                               'or the plant becomes worse, get '
                                                               'advice from an agriculture expert '
                                                               'before applying another '
                                                               'treatment.'],
                                                 'prevention': ['Check the crop often so you can '
                                                                'notice new spots, insects or '
                                                                'changes early.',
                                                                'Remove fallen leaves and damaged '
                                                                'plant parts from the field; '
                                                                'dispose of them safely.',
                                                                'Keep enough space between plants '
                                                                'and manage crowded growth so air '
                                                                'can move through the crop.',
                                                                'Check plants regularly for '
                                                                'insects that may spread disease '
                                                                'or damage leaves. Use only '
                                                                'locally approved control methods.',
                                                                'Use healthy seeds or planting '
                                                                'material, clean tools after use, '
                                                                'and follow crop-rotation advice '
                                                                'suitable for your area.']},
 'Tomato_Target_Spot': {'display_name': 'Tomato - Target Spot',
                        'status': 'Disease Detected',
                        'risk': 'High',
                        'severity': 'High',
                        'symptoms': ['Circular brown spots or damaged areas may appear.',
                                     'rings like a target may appear.',
                                     'Leaves can dry under severe infection.'],
                        'treatment': ['Check the affected plant and nearby plants for the same '
                                      'signs. Compare leaves, stems and fruits before deciding '
                                      'what treatment is needed.',
                                      'Remove leaves, fruits or plant parts that are badly '
                                      'affected, if this is suitable for the crop. Keep them away '
                                      'from healthy plants and dispose of them safely according to '
                                      'local advice.',
                                      'Collect fallen infected leaves and damaged fruits from '
                                      'around the plants. Keep the field or orchard clean.',
                                      'Avoid watering over the leaves when possible. Water near '
                                      'the soil and allow wet leaves to dry.',
                                      'Ask a local agriculture officer to confirm the disease and '
                                      'recommend a treatment suitable for this crop and disease.',
                                      'If a fungicide is recommended, use only a product approved '
                                      'for this crop and disease. Follow the label for dose, '
                                      'mixing, timing, harvest waiting period and protective '
                                      'clothing. Never guess the dose or mix products unless the '
                                      'label allows it.',
                                      'Check the crop again over the next few days. If the problem '
                                      'spreads or the plant becomes worse, get advice from an '
                                      'agriculture expert before applying another treatment.'],
                        'prevention': ['Check the crop often so you can notice new spots, insects '
                                       'or changes early.',
                                       'Remove fallen leaves and damaged plant parts from the '
                                       'field; dispose of them safely.',
                                       'Keep enough space between plants and manage crowded growth '
                                       'so air can move through the crop.',
                                       'Avoid splashing soil or water onto leaves. Water near the '
                                       'base of the plant when possible.',
                                       'Use healthy seeds or planting material, clean tools after '
                                       'use, and follow crop-rotation advice suitable for your '
                                       'area.']},
 'Tomato_Tomato_Yellow_Leaf_Curl_Virus': {'display_name': 'Tomato - Yellow Leaf Curl Virus',
                                          'status': 'Disease Detected',
                                          'risk': 'High',
                                          'severity': 'High',
                                          'symptoms': ['Leaves may curl upward.',
                                                       'Leaves may become yellow and twisted or '
                                                       'misshapen.',
                                                       'Plant growth can become slow or poor.'],
                                          'treatment': ['Check the affected plant and nearby '
                                                        'plants for the same signs. Compare '
                                                        'leaves, stems and fruits before deciding '
                                                        'what treatment is needed.',
                                                        'There may be no spray that cures a plant '
                                                        'once a virus has infected it. Do not '
                                                        'spend money on a product that claims to '
                                                        'cure the virus without trusted local '
                                                        'advice.',
                                                        'Mark the affected plants and ask an '
                                                        'agriculture officer to confirm the '
                                                        'problem. Remove badly affected plants '
                                                        'only if local crop advice recommends it.',
                                                        'Check for insects that can spread the '
                                                        'disease, such as whiteflies or aphids, '
                                                        'and manage them using locally approved '
                                                        'methods.',
                                                        'Clean tools after working on affected '
                                                        'plants. Avoid moving from affected plants '
                                                        'to healthy plants without cleaning your '
                                                        'hands and tools.',
                                                        'Check the crop again over the next few '
                                                        'days. If the problem spreads or the plant '
                                                        'becomes worse, get advice from an '
                                                        'agriculture expert before applying '
                                                        'another treatment.'],
                                          'prevention': ['Check the crop often so you can notice '
                                                         'new spots, insects or changes early.',
                                                         'Remove fallen leaves and damaged plant '
                                                         'parts from the field; dispose of them '
                                                         'safely.',
                                                         'Keep enough space between plants and '
                                                         'manage crowded growth so air can move '
                                                         'through the crop.',
                                                         'Check plants regularly for insects that '
                                                         'may spread disease or damage leaves. Use '
                                                         'only locally approved control methods.',
                                                         'Use healthy seeds or planting material, '
                                                         'clean tools after use, and follow '
                                                         'crop-rotation advice suitable for your '
                                                         'area.']},
 'Tomato_Tomato_mosaic_virus': {'display_name': 'Tomato - Mosaic Virus',
                                'status': 'Disease Detected',
                                'risk': 'High',
                                'severity': 'High',
                                'symptoms': ['patchy green and yellow patterns may appear.',
                                             'Leaves may become twisted or misshapen.',
                                             'Plant growth may be reduced.'],
                                'treatment': ['Check the affected plant and nearby plants for the '
                                              'same signs. Compare leaves, stems and fruits before '
                                              'deciding what treatment is needed.',
                                              'There may be no spray that cures a plant once a '
                                              'virus has infected it. Do not spend money on a '
                                              'product that claims to cure the virus without '
                                              'trusted local advice.',
                                              'Mark the affected plants and ask an agriculture '
                                              'officer to confirm the problem. Remove badly '
                                              'affected plants only if local crop advice '
                                              'recommends it.',
                                              'Check for insects that can spread the disease, such '
                                              'as whiteflies or aphids, and manage them using '
                                              'locally approved methods.',
                                              'Clean tools after working on affected plants. Avoid '
                                              'moving from affected plants to healthy plants '
                                              'without cleaning your hands and tools.',
                                              'Check the crop again over the next few days. If the '
                                              'problem spreads or the plant becomes worse, get '
                                              'advice from an agriculture expert before applying '
                                              'another treatment.'],
                                'prevention': ['Check the crop often so you can notice new spots, '
                                               'insects or changes early.',
                                               'Remove fallen leaves and damaged plant parts from '
                                               'the field; dispose of them safely.',
                                               'Keep enough space between plants and manage '
                                               'crowded growth so air can move through the crop.',
                                               'Check plants regularly for insects that may spread '
                                               'disease or damage leaves. Use only locally '
                                               'approved control methods.',
                                               'Use healthy seeds or planting material, clean '
                                               'tools after use, and follow crop-rotation advice '
                                               'suitable for your area.']},
 'Tomato_healthy': {'display_name': 'Tomato - Healthy',
                    'status': 'Healthy',
                    'risk': 'Low',
                    'severity': 'None',
                    'symptoms': ['No major disease pattern detected.',
                                 'The image was classified as healthy.'],
                    'treatment': ['No disease treatment is needed based on this photo. Keep '
                                  'checking your tomato plants because problems can appear later.',
                                  'Water the crop according to its needs and avoid keeping the '
                                  'soil too wet or too dry.',
                                  'Use balanced manure or fertilizer based on soil needs and local '
                                  'agriculture advice.',
                                  'If you notice new spots, wilting or unusual growth, take '
                                  'another clear photo and ask an agriculture expert.'],
                    'prevention': ['Check your tomato plants often, including the underside of '
                                   'leaves.',
                                   'Water carefully and avoid keeping leaves wet for a long time.',
                                   'Keep the field clean and remove badly damaged plant parts.',
                                   'Use healthy seeds or planting material and follow local '
                                   'crop-care advice.']}}



# ============================================================
# FALLBACK INFORMATION
# ============================================================

def get_disease_info(class_name):

    info = DISEASE_INFO.get(class_name)

    if info:
        return info

    return {
        "display_name":
            class_name.replace(
                "_",
                " "
            ).title(),

        "status":
            "Prediction Available",

        "risk":
            "Unknown",

        "severity":
            "Unknown",

        "symptoms": [],

        "treatment": [
            "Consult a qualified agricultural expert."
        ],

        "prevention": [
            "Continue regular crop monitoring."
        ]
    }


# ============================================================
# MODEL STATE
# ============================================================

MODEL = None

MODEL_ERROR = None


# ============================================================
# LOAD MODEL
# ============================================================

def load_disease_model():

    global MODEL
    global MODEL_ERROR

    if MODEL is not None:
        return MODEL

    if not TENSORFLOW_AVAILABLE:

        MODEL_ERROR = (
            "TensorFlow is not available."
        )

        return None

    if not MODEL_PATH.exists():

        MODEL_ERROR = (
            f"Disease model not found: "
            f"{MODEL_PATH}"
        )

        logger.error(
            MODEL_ERROR
        )

        return None

    try:

        logger.info(
            "Loading disease model: %s",
            MODEL_PATH
        )

        MODEL = load_model(
            str(MODEL_PATH),
            compile=False
        )

        MODEL_ERROR = None

        logger.info(
            "Model input shape: %s",
            MODEL.input_shape
        )

        logger.info(
            "Model output shape: %s",
            MODEL.output_shape
        )

        # ----------------------------------------------------
        # VERIFY OUTPUT CLASS COUNT
        # ----------------------------------------------------

        output_shape = MODEL.output_shape

        if isinstance(
            output_shape,
            list
        ):
            output_shape = output_shape[0]

        output_classes = output_shape[-1]

        logger.info(
            "Model output classes: %s",
            output_classes
        )

        logger.info(
            "Configured classes: %s",
            len(CLASS_NAMES)
        )

        if output_classes != len(CLASS_NAMES):

            MODEL_ERROR = (
                "Model/class mismatch: "
                f"model outputs {output_classes} "
                f"classes but disease.py contains "
                f"{len(CLASS_NAMES)} classes."
            )

            logger.error(
                MODEL_ERROR
            )

            MODEL = None

            return None

        logger.info(
            "Disease model loaded successfully."
        )

        return MODEL

    except Exception as exc:

        MODEL = None

        MODEL_ERROR = str(exc)

        logger.exception(
            "Failed to load disease model."
        )

        return None


# ============================================================
# FILE VALIDATION
# ============================================================

def allowed_file(filename):

    if not filename:
        return False

    if "." not in filename:
        return False

    extension = (
        filename
        .rsplit(".", 1)[1]
        .lower()
        .strip()
    )

    return extension in ALLOWED_EXTENSIONS


# ============================================================
# VALIDATE FILE
# ============================================================

def validate_uploaded_file(file):

    if file is None:

        return (
            False,
            "No image was uploaded."
        )

    if not file.filename:

        return (
            False,
            "Please select an image."
        )

    if not allowed_file(
        file.filename
    ):

        return (
            False,
            "Only JPG, JPEG, PNG and WEBP images are allowed."
        )

    return (
        True,
        None
    )


# ============================================================
# IMAGE PREPROCESSING
# ============================================================

def prepare_image(image_path):

    if not TENSORFLOW_AVAILABLE:

        raise RuntimeError(
            "TensorFlow is not available."
        )

    if image is None:

        raise RuntimeError(
            "Keras image preprocessing is unavailable."
        )

    # --------------------------------------------------------
    # LOAD IMAGE
    # --------------------------------------------------------

    img = image.load_img(
        str(image_path),
        target_size=IMG_SIZE,
        color_mode="rgb"
    )

    # --------------------------------------------------------
    # ARRAY
    # --------------------------------------------------------

    img_array = image.img_to_array(
        img
    )

    # --------------------------------------------------------
    # FLOAT32
    # --------------------------------------------------------

    img_array = img_array.astype(
        np.float32
    )

    # --------------------------------------------------------
    # IMPORTANT
    #
    # DO NOT DIVIDE BY 255 HERE.
    #
    # Current disease_model.keras already contains:
    #
    # layers.Rescaling(1./255)
    #
    # Therefore model performs normalization internally.
    # --------------------------------------------------------

    # --------------------------------------------------------
    # BATCH
    # --------------------------------------------------------

    img_array = np.expand_dims(
        img_array,
        axis=0
    )

    # --------------------------------------------------------
    # CHECK
    # --------------------------------------------------------

    expected_shape = (
        1,
        128,
        128,
        3
    )

    if img_array.shape != expected_shape:

        raise ValueError(
            "Prepared image has wrong shape. "
            f"Expected {expected_shape}, "
            f"found {img_array.shape}"
        )

    logger.info(
        "Prepared image shape: %s",
        img_array.shape
    )

    logger.info(
        "Prepared image dtype: %s",
        img_array.dtype
    )

    logger.info(
        "Prepared image range: %.2f - %.2f",
        float(np.min(img_array)),
        float(np.max(img_array))
    )

    return img_array


# ============================================================
# PREDICT IMAGE
# ============================================================

def predict_image(image_path):

    model = load_disease_model()

    if model is None:

        raise RuntimeError(
            MODEL_ERROR
            or
            "Disease model is unavailable."
        )

    # --------------------------------------------------------
    # PREPARE
    # --------------------------------------------------------

    processed_image = prepare_image(
        image_path
    )

    # --------------------------------------------------------
    # PREDICT
    # --------------------------------------------------------

    predictions = model.predict(
        processed_image,
        verbose=0
    )

    # --------------------------------------------------------
    # HANDLE MODEL OUTPUT
    # --------------------------------------------------------

    if isinstance(
        predictions,
        list
    ):

        if len(predictions) == 0:

            raise RuntimeError(
                "The model returned an empty prediction."
            )

        predictions = predictions[0]

    predictions = np.asarray(
        predictions
    ).flatten()

    logger.info(
        "Prediction output shape: %s",
        predictions.shape
    )

    # --------------------------------------------------------
    # EMPTY CHECK
    # --------------------------------------------------------

    if predictions.size == 0:

        raise RuntimeError(
            "The model returned an empty prediction."
        )

    # --------------------------------------------------------
    # CLASS COUNT
    # --------------------------------------------------------

    if predictions.size != len(
        CLASS_NAMES
    ):

        raise RuntimeError(

            "Model output/class mismatch. "

            f"Model returned {predictions.size} "
            f"outputs, but {len(CLASS_NAMES)} "
            "classes are configured."

        )

    # --------------------------------------------------------
    # NUMERIC SAFETY
    # --------------------------------------------------------

    predictions = predictions.astype(
        np.float32
    )

    if not np.all(
        np.isfinite(predictions)
    ):

        raise RuntimeError(
            "The model returned invalid prediction values."
        )

    # --------------------------------------------------------
    # CONVERT TO PROBABILITIES
    #
    # Current model is expected to return probabilities.
    # If output is not probability-like, apply softmax.
    # --------------------------------------------------------

    prediction_sum = float(
        np.sum(predictions)
    )

    prediction_min = float(
        np.min(predictions)
    )

    prediction_max = float(
        np.max(predictions)
    )

    logger.info(
        "Prediction raw range: %.6f - %.6f",
        prediction_min,
        prediction_max
    )

    logger.info(
        "Prediction raw sum: %.6f",
        prediction_sum
    )

    if (
        prediction_min < 0
        or
        prediction_max > 1
        or
        not np.isclose(
            prediction_sum,
            1.0,
            atol=0.05
        )
    ):

        predictions = (
            tf.nn.softmax(
                predictions
            ).numpy()
        )

    else:

        # Safety normalization
        if prediction_sum > 0:

            predictions = (
                predictions
                / prediction_sum
            )

    # --------------------------------------------------------
    # FINAL PROBABILITY CHECK
    # --------------------------------------------------------

    if not np.all(
        np.isfinite(predictions)
    ):

        raise RuntimeError(
            "Invalid probability values generated."
        )

    # --------------------------------------------------------
    # BEST CLASS
    # --------------------------------------------------------

    predicted_index = int(
        np.argmax(
            predictions
        )
    )

    if (
        predicted_index < 0
        or
        predicted_index >= len(
            CLASS_NAMES
        )
    ):

        raise RuntimeError(
            "Invalid predicted class index."
        )

    predicted_class = (
        CLASS_NAMES[
            predicted_index
        ]
    )

    confidence = float(
        predictions[
            predicted_index
        ] * 100
    )

    confidence = round(
        confidence,
        2
    )

    # --------------------------------------------------------
    # TOP 5
    # --------------------------------------------------------

    ranked_indices = np.argsort(
        predictions
    )[::-1]

    top_predictions = []

    for index in ranked_indices[:5]:

        index = int(index)

        class_name = (
            CLASS_NAMES[index]
        )

        info = get_disease_info(
            class_name
        )

        score = float(
            predictions[index] * 100
        )

        top_predictions.append({

            "class":
                class_name,

            "name":
                info[
                    "display_name"
                ],

            "confidence":
                round(
                    score,
                    2
                )
        })

    # --------------------------------------------------------
    # INFORMATION
    # --------------------------------------------------------

    info = get_disease_info(
        predicted_class
    )

    # --------------------------------------------------------
    # RELIABILITY
    # --------------------------------------------------------

    if confidence >= 85:

        reliability = "High"

    elif confidence >= 65:

        reliability = "Medium"

    else:

        reliability = "Low"

    # --------------------------------------------------------
    # RISK
    # --------------------------------------------------------

    if "healthy" in predicted_class.lower():

        risk = "Low"

    elif confidence >= 85:

        risk = "High"

    elif confidence >= 65:

        risk = "Medium"

    else:

        risk = "Uncertain"

    # --------------------------------------------------------
    # CROP
    # --------------------------------------------------------

    crop = predicted_class.split(
        "_",
        1
    )[0]

    # --------------------------------------------------------
    # RESULT
    # --------------------------------------------------------

    result = {

        "prediction":
            predicted_class,

        "display_name":
            info[
                "display_name"
            ],

        "confidence":
            confidence,

        "status":
            info[
                "status"
            ],

        "risk":
            risk,

        "severity":
            info[
                "severity"
            ],

        "reliability":
            reliability,

        "crop":
            crop,

        "symptoms":
            info[
                "symptoms"
            ],

        "treatment":
            info[
                "treatment"
            ],

        "prevention":
            info[
                "prevention"
            ],

        "top_predictions":
            top_predictions,

        "model":
            "KisanVision360+ CNN",

        "model_version":
            "disease-model-v1",

        "image_size":
            "128x128",

        "timestamp":
            datetime.utcnow().isoformat()

    }

    # --------------------------------------------------------
    # LOG
    # --------------------------------------------------------

    logger.info(
        "Disease prediction: %s | %.2f%%",
        predicted_class,
        confidence
    )

    return result


# ============================================================
# FARMER CHECK
# ============================================================

def farmer_required():

    role = (
        session.get(
            "role",
            ""
        )
        or ""
    )

    return (
        role.lower().strip()
        == "farmer"
    )


# ============================================================
# DISEASE PAGE
# ============================================================

@disease_bp.route(
    "/disease",
    methods=["GET"]
)
def disease():

    if not farmer_required():

        flash(
            "Please login as a farmer to use Disease Detection.",
            "warning"
        )

        return redirect(
            url_for(
                "auth.login"
            )
        )

    return render_template(
        "disease.html"
    )


# ============================================================
# PREDICT DISEASE
# ============================================================

@disease_bp.route(
    "/predict-disease",
    methods=["POST"]
)
def predict_disease():

    if not farmer_required():

        if request.is_json:

            return jsonify({

                "success":
                    False,

                "message":
                    "Farmer login required."

            }), 401

        flash(
            "Please login as a farmer.",
            "warning"
        )

        return redirect(
            url_for(
                "auth.login"
            )
        )

    # --------------------------------------------------------
    # GET IMAGE
    # --------------------------------------------------------

    uploaded_file = request.files.get(
        "image"
    )

    if uploaded_file is None:

        uploaded_file = request.files.get(
            "file"
        )

    # --------------------------------------------------------
    # VALIDATE
    # --------------------------------------------------------

    valid, error = (
        validate_uploaded_file(
            uploaded_file
        )
    )

    if not valid:

        if request.accept_mimetypes.accept_html:

            flash(
                error,
                "danger"
            )

            return redirect(
                url_for(
                    "disease.disease"
                )
            )

        return jsonify({

            "success":
                False,

            "message":
                error

        }), 400

    file_path = None

    try:

        # ----------------------------------------------------
        # SECURE NAME
        # ----------------------------------------------------

        original_name = (
            secure_filename(
                uploaded_file.filename
            )
        )

        if not original_name:

            return jsonify({

                "success":
                    False,

                "message":
                    "Invalid image filename."

            }), 400

        # ----------------------------------------------------
        # UNIQUE NAME
        # ----------------------------------------------------

        timestamp = (
            datetime.utcnow()
            .strftime(
                "%Y%m%d%H%M%S%f"
            )
        )

        filename = (
            f"disease_"
            f"{timestamp}_"
            f"{original_name}"
        )

        file_path = (
            UPLOAD_FOLDER
            / filename
        )

        # ----------------------------------------------------
        # SAVE
        # ----------------------------------------------------

        uploaded_file.save(
            str(file_path)
        )

        # ----------------------------------------------------
        # SIZE
        # ----------------------------------------------------

        file_size = (
            file_path.stat().st_size
        )

        if file_size > MAX_IMAGE_SIZE_BYTES:

            file_path.unlink(
                missing_ok=True
            )

            return jsonify({

                "success":
                    False,

                "message":
                    (
                        f"Image size must be below "
                        f"{MAX_IMAGE_SIZE_MB} MB."
                    )

            }), 400

        # ----------------------------------------------------
        # PREDICT
        # ----------------------------------------------------

        result = predict_image(
            file_path
        )

        # ----------------------------------------------------
        # IMAGE URL
        # ----------------------------------------------------

        result["image_url"] = url_for(

            "static",

            filename=(
                f"uploads/disease/"
                f"{filename}"
            )

        )

        result["filename"] = (
            filename
        )

        # ----------------------------------------------------
        # HTML
        # ----------------------------------------------------

        if request.accept_mimetypes.accept_html:

            return render_template(

                "disease.html",

                prediction=
                    result[
                        "display_name"
                    ],

                confidence=
                    result[
                        "confidence"
                    ],

                status=
                    result[
                        "status"
                    ],

                symptoms=
                    result[
                        "symptoms"
                    ],

                treatment=
                    result[
                        "treatment"
                    ],

                prevention=
                    result[
                        "prevention"
                    ],

                risk=
                    result[
                        "risk"
                    ],

                severity=
                    result[
                        "severity"
                    ],

                reliability=
                    result[
                        "reliability"
                    ],

                crop=
                    result[
                        "crop"
                    ],

                top_predictions=
                    result[
                        "top_predictions"
                    ],

                image=
                    result[
                        "filename"
                    ],

                image_url=
                    result[
                        "image_url"
                    ],

                disease_result=
                    result

            )

        # ----------------------------------------------------
        # JSON
        # ----------------------------------------------------

        return jsonify({

            "success":
                True,

            "message":
                "Disease prediction completed.",

            "data":
                result

        })

    except Exception as exc:

        logger.exception(
            "Disease prediction failed."
        )

        if file_path is not None:

            try:

                file_path.unlink(
                    missing_ok=True
                )

            except Exception:

                pass

        if request.accept_mimetypes.accept_html:

            flash(

                (
                    "Disease prediction failed: "
                    f"{str(exc)}"
                ),

                "danger"

            )

            return redirect(
                url_for(
                    "disease.disease"
                )
            )

        return jsonify({

            "success":
                False,

            "message":
                "Disease prediction failed.",

            "error":
                str(exc)

        }), 500


# ============================================================
# JSON API
# ============================================================

@disease_bp.route(
    "/api/disease/predict",
    methods=["POST"]
)
def api_predict_disease():

    if not farmer_required():

        return jsonify({

            "success":
                False,

            "message":
                "Farmer login required."

        }), 401

    uploaded_file = request.files.get(
        "image"
    )

    if uploaded_file is None:

        uploaded_file = request.files.get(
            "file"
        )

    valid, error = (
        validate_uploaded_file(
            uploaded_file
        )
    )

    if not valid:

        return jsonify({

            "success":
                False,

            "message":
                error

        }), 400

    file_path = None

    try:

        original_name = (
            secure_filename(
                uploaded_file.filename
            )
        )

        if not original_name:

            return jsonify({

                "success":
                    False,

                "message":
                    "Invalid image filename."

            }), 400

        timestamp = (
            datetime.utcnow()
            .strftime(
                "%Y%m%d%H%M%S%f"
            )
        )

        filename = (
            f"api_disease_"
            f"{timestamp}_"
            f"{original_name}"
        )

        file_path = (
            UPLOAD_FOLDER
            / filename
        )

        uploaded_file.save(
            str(file_path)
        )

        if (
            file_path.stat().st_size
            > MAX_IMAGE_SIZE_BYTES
        ):

            file_path.unlink(
                missing_ok=True
            )

            return jsonify({

                "success":
                    False,

                "message":
                    (
                        f"Image size must be below "
                        f"{MAX_IMAGE_SIZE_MB} MB."
                    )

            }), 400

        result = predict_image(
            file_path
        )

        result["filename"] = (
            filename
        )

        result["image_url"] = url_for(

            "static",

            filename=(
                f"uploads/disease/"
                f"{filename}"
            )

        )

        return jsonify({

            "success":
                True,

            "message":
                "Disease prediction completed.",

            "data":
                result

        })

    except Exception as exc:

        logger.exception(
            "API disease prediction failed."
        )

        if file_path is not None:

            try:

                file_path.unlink(
                    missing_ok=True
                )

            except Exception:

                pass

        return jsonify({

            "success":
                False,

            "message":
                "Prediction failed.",

            "error":
                str(exc)

        }), 500


# ============================================================
# CLASSES API
# ============================================================

@disease_bp.route(
    "/api/disease/classes",
    methods=["GET"]
)
def disease_classes():

    classes = []

    for class_name in CLASS_NAMES:

        info = get_disease_info(
            class_name
        )

        classes.append({

            "id":
                class_name,

            "name":
                info[
                    "display_name"
                ],

            "status":
                info[
                    "status"
                ],

            "risk":
                info[
                    "risk"
                ]

        })

    return jsonify({

        "success":
            True,

        "count":
            len(classes),

        "classes":
            classes

    })


# ============================================================
# SINGLE DISEASE DETAILS
# ============================================================

@disease_bp.route(
    "/api/disease/<path:disease_name>",
    methods=["GET"]
)
def disease_details(
    disease_name
):

    disease_name = (
        disease_name
        .strip()
    )

    if disease_name not in CLASS_NAMES:

        return jsonify({

            "success":
                False,

            "message":
                "Disease class not found."

        }), 404

    info = get_disease_info(
        disease_name
    )

    return jsonify({

        "success":
            True,

        "data": {

            "id":
                disease_name,

            **info

        }

    })


# ============================================================
# MODEL HEALTH
# ============================================================

@disease_bp.route(
    "/api/disease/health",
    methods=["GET"]
)
def disease_health():

    model_exists = (
        MODEL_PATH.exists()
    )

    model_loaded = (
        MODEL is not None
    )

    # Load model for health check
    if (
        model_exists
        and not model_loaded
    ):

        load_disease_model()

        model_loaded = (
            MODEL is not None
        )

    actual_input_shape = None
    actual_output_shape = None
    actual_output_classes = None

    if MODEL is not None:

        try:

            actual_input_shape = (
                list(
                    MODEL.input_shape
                )
                if isinstance(
                    MODEL.input_shape,
                    tuple
                )
                else str(
                    MODEL.input_shape
                )
            )

        except Exception:

            pass

        try:

            actual_output_shape = (
                list(
                    MODEL.output_shape
                )
                if isinstance(
                    MODEL.output_shape,
                    tuple
                )
                else str(
                    MODEL.output_shape
                )
            )

        except Exception:

            pass

        try:

            shape = MODEL.output_shape

            if isinstance(
                shape,
                list
            ):
                shape = shape[0]

            actual_output_classes = (
                shape[-1]
            )

        except Exception:

            pass

    return jsonify({

        "success":
            (
                model_exists
                and model_loaded
                and actual_output_classes
                == len(CLASS_NAMES)
            ),

        "service":
            "Disease Detection",

        "model_exists":
            model_exists,

        "model_loaded":
            model_loaded,

        "tensorflow_available":
            TENSORFLOW_AVAILABLE,

        "model_path":
            str(MODEL_PATH),

        "configured_classes":
            len(CLASS_NAMES),

        "actual_model_output_classes":
            actual_output_classes,

        "configured_input_size":
            list(IMG_SIZE),

        "actual_model_input_shape":
            actual_input_shape,

        "actual_model_output_shape":
            actual_output_shape,

        "error":
            MODEL_ERROR

    })


# ============================================================
# SIMPLE TEST
# ============================================================

@disease_bp.route(
    "/api/disease/test",
    methods=["GET"]
)
def disease_test():

    return jsonify({

        "success":
            True,

        "service":
            "KisanVision360+ Disease Detection",

        "message":
            "Disease route is working.",

        "classes":
            len(CLASS_NAMES),

        "model_path":
            str(MODEL_PATH),

        "model_exists":
            MODEL_PATH.exists(),

        "tensorflow_available":
            TENSORFLOW_AVAILABLE

    })


# ============================================================
# INTELLIGENCE SUMMARY
# ============================================================

@disease_bp.route(
    "/api/disease/intelligence",
    methods=["POST"]
)
def disease_intelligence():

    if not farmer_required():

        return jsonify({

            "success":
                False,

            "message":
                "Farmer login required."

        }), 401

    data = (
        request.get_json(
            silent=True
        )
        or {}
    )

    prediction = str(
        data.get(
            "prediction",
            ""
        )
    ).strip()

    try:

        confidence = float(
            data.get(
                "confidence",
                0
            )
            or 0
        )

    except (
        TypeError,
        ValueError
    ):

        confidence = 0

    if prediction not in CLASS_NAMES:

        return jsonify({

            "success":
                False,

            "message":
                "Invalid disease class."

        }), 400

    confidence = max(
        0,
        min(
            100,
            confidence
        )
    )

    info = get_disease_info(
        prediction
    )

    if "healthy" in prediction.lower():

        priority = (
            "Routine Monitoring"
        )

    elif confidence >= 85:

        priority = (
            "Immediate Field Inspection"
        )

    elif confidence >= 65:

        priority = (
            "Inspect Within 24 Hours"
        )

    else:

        priority = (
            "Manual Verification Recommended"
        )

    return jsonify({

        "success":
            True,

        "data": {

            "disease":
                info[
                    "display_name"
                ],

            "confidence":
                confidence,

            "risk":
                info[
                    "risk"
                ],

            "priority":
                priority,

            "recommended_actions":
                info[
                    "treatment"
                ],

            "prevention":
                info[
                    "prevention"
                ],

            "next_step":
                (
                    "For severe or uncertain cases, "
                    "confirm the diagnosis with a "
                    "qualified agricultural expert."
                )

        }

    })


# ============================================================
# PRELOAD MODEL
# ============================================================

def initialize_disease_service():

    try:

        model = (
            load_disease_model()
        )

        return (
            model is not None
        )

    except Exception:

        logger.exception(
            "Disease service initialization failed."
        )

        return False


# ============================================================
# END
# ============================================================