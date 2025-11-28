from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from .forms import EncryptForm, DecryptForm, WatermarkForm
from .crypto_module import aes_crypto
from .stego_module import stego
from .forensic_module import logger
import os
import json
import base64
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import io
from django.conf import settings
from .auth_utils import create_user, authenticate_user, make_jwt, get_user_from_request, JWT_COOKIE_NAME, JWT_EXP_MIN

MEDIA_PATH = "media/"

def home(request):
    fe = os.environ.get('FRONTEND_URL') or getattr(settings, 'FRONTEND_URL', None)
    if fe:
        return redirect(fe)
    return render(request, 'home.html')

# API Views for Frontend

@api_view(['POST'])
@csrf_exempt
def api_register(request):
    try:
        data = request.data if hasattr(request, 'data') else json.loads(request.body.decode() or '{}')
        email = (data.get('email') or '').strip()
        password = data.get('password') or ''
        name = data.get('name') or None
        if not email or not password:
            return Response({'success': False, 'error': 'Email and password are required'}, status=400)
        user = create_user(email, password, name)
        token = make_jwt({
            'sub': user['email'],
            'name': user.get('name'),
        })
        resp = Response({'success': True, 'user': user})
        resp.set_cookie(
            JWT_COOKIE_NAME,
            token,
            httponly=True,
            samesite=('Lax' if settings.DEBUG else 'None'),
            secure=(False if settings.DEBUG else True),
            max_age=JWT_EXP_MIN * 60,
        )
        return resp
    except ValueError as ve:
        return Response({'success': False, 'error': str(ve)}, status=400)
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=500)

@api_view(['POST'])
@csrf_exempt
def api_login(request):
    try:
        data = request.data if hasattr(request, 'data') else json.loads(request.body.decode() or '{}')
        email = (data.get('email') or '').strip()
        password = data.get('password') or ''
        if not email or not password:
            return Response({'success': False, 'error': 'Email and password are required'}, status=400)
        user = authenticate_user(email, password)
        if not user:
            return Response({'success': False, 'error': 'Invalid credentials'}, status=401)
        token = make_jwt({
            'sub': user['email'],
            'name': user.get('name'),
        })
        resp = Response({'success': True, 'user': user})
        resp.set_cookie(
            JWT_COOKIE_NAME,
            token,
            httponly=True,
            samesite=('Lax' if settings.DEBUG else 'None'),
            secure=(False if settings.DEBUG else True),
            max_age=JWT_EXP_MIN * 60,
        )
        return resp
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=500)

@api_view(['GET'])
def api_user(request):
    try:
        user = get_user_from_request(request)
        if not user:
            return Response({'success': False, 'error': 'Unauthorized'}, status=401)
        return Response({'success': True, 'user': user})
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=500)

@api_view(['POST'])
@csrf_exempt
def api_logout(request):
    try:
        resp = Response({'success': True})
        # Clear cookie by setting max_age=0
        resp.set_cookie(
            JWT_COOKIE_NAME,
            '',
            httponly=True,
            samesite=('Lax' if settings.DEBUG else 'None'),
            secure=(False if settings.DEBUG else True),
            max_age=0,
        )
        return resp
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=500)

 

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
@csrf_exempt
def api_encrypt(request):
    """API endpoint for encrypting and hiding messages"""
    try:
        message = request.data.get('message')
        keyword = request.data.get('keyword')
        image = request.FILES.get('image')
        
        if not all([message, keyword, image]):
            return Response({
                'success': False,
                'error': 'Missing required fields: message, keyword, or image'
            }, status=400)
        
        enc_msg = aes_crypto.encrypt_message(message, keyword)
        image_path = os.path.join(MEDIA_PATH, image.name)
        with open(image_path, 'wb+') as dest:
            for chunk in image.chunks():
                dest.write(chunk)
        stem = Path(image.name).stem
        output_filename = f"stego_{stem}.png"
        output_path = os.path.join(MEDIA_PATH, output_filename)
        stego.hide_text_in_image(image_path, enc_msg, output_path)
        _u = get_user_from_request(request)
        _uname = (_u.get('name') or _u.get('email')) if _u else 'Anonymous'
        logger.log_event(_uname, "Encrypt & Hide", f"Message hidden in {output_path}")
        relative_media_url = f"/media/{output_filename}"
        absolute_download_url = request.build_absolute_uri(relative_media_url)
        return Response({
            'success': True,
            'filename': output_filename,
            'message': 'Message successfully hidden in image',
            'download_url': absolute_download_url
        })
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=500)

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
@csrf_exempt
def api_watermark(request):
    try:
        image = request.FILES.get('image')
        wm_image = request.FILES.get('watermark_image')
        text = request.data.get('text')
        position = request.data.get('position', 'bottom-right')
        opacity = int(request.data.get('opacity', '40'))
        scale = int(request.data.get('scale', '25'))

        if not image:
            return Response({'success': False, 'error': 'Missing image file'}, status=400)

        base_path = os.path.join(MEDIA_PATH, image.name)
        with open(base_path, 'wb+') as dest:
            for chunk in image.chunks():
                dest.write(chunk)

        wm_path = None
        if wm_image:
            wm_path = os.path.join(MEDIA_PATH, f"wm_{wm_image.name}")
            with open(wm_path, 'wb+') as dest:
                for chunk in wm_image.chunks():
                    dest.write(chunk)

        stem = Path(image.name).stem
        output_filename = f"watermark_{stem}.png"
        output_path = os.path.join(MEDIA_PATH, output_filename)

        _apply_watermark(base_path, output_path,
                         watermark_image_path=wm_path,
                         text=text if text else None,
                         position=position,
                         opacity=opacity,
                         scale_percent=scale)

        _u = get_user_from_request(request)
        _uname = (_u.get('name') or _u.get('email')) if _u else 'Anonymous'
        logger.log_event(_uname, "Watermark", f"Watermark applied to {output_path}")
        absolute_download_url = request.build_absolute_uri(f"/media/{output_filename}")
        return Response({'success': True, 'filename': output_filename, 'download_url': absolute_download_url})
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=500)

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
@csrf_exempt
def api_watermark_batch(request):
    try:
        images = request.FILES.getlist('images')
        wm_image = request.FILES.get('watermark_image')
        text = request.data.get('text')
        position = request.data.get('position', 'bottom-right')
        opacity = int(request.data.get('opacity', '40'))
        scale = int(request.data.get('scale', '25'))

        if not images:
            return Response({'success': False, 'error': 'Missing images[] files'}, status=400)

        results = []

        wm_path = None
        if wm_image:
            wm_path = os.path.join(MEDIA_PATH, f"wm_{wm_image.name}")
            with open(wm_path, 'wb+') as dest:
                for chunk in wm_image.chunks():
                    dest.write(chunk)

        for img in images:
            base_path = os.path.join(MEDIA_PATH, img.name)
            with open(base_path, 'wb+') as dest:
                for chunk in img.chunks():
                    dest.write(chunk)

            stem = Path(img.name).stem
            output_filename = f"watermark_{stem}.png"
            output_path = os.path.join(MEDIA_PATH, output_filename)

            _apply_watermark(base_path, output_path,
                             watermark_image_path=wm_path,
                             text=text if text else None,
                             position=position,
                             opacity=opacity,
                             scale_percent=scale)

            absolute_download_url = request.build_absolute_uri(f"/media/{output_filename}")
            results.append({'filename': output_filename, 'download_url': absolute_download_url})

        _u = get_user_from_request(request)
        _uname = (_u.get('name') or _u.get('email')) if _u else 'Anonymous'
        logger.log_event(_uname, "Watermark Batch", f"Processed {len(results)} images")
        return Response({'success': True, 'results': results})
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=500)

@api_view(['GET'])
def api_presets_list(request):
    try:
        from .auth_utils import get_client, MONGO_DB_NAME
        col = get_client()[MONGO_DB_NAME]["presets"]
        docs = list(col.find({}))
        presets = {}
        for d in docs:
            key = d.get("name") or d.get("_id")
            item = dict(d)
            if "_id" in item:
                item["id"] = str(item.pop("_id"))
            for k in ("created_at", "updated_at"):
                v = item.get(k)
                if hasattr(v, 'isoformat'):
                    try:
                        item[k] = v.isoformat()
                    except Exception:
                        pass
            if key:
                presets[str(key)] = {
                    'position': item.get('position', 'bottom-right'),
                    'opacity': int(item.get('opacity', 40)),
                    'scale': int(item.get('scale', 25)),
                    'text': item.get('text', ''),
                }
        return Response({'success': True, 'presets': presets})
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=500)

@api_view(['POST'])
@csrf_exempt
def api_presets_save(request):
    try:
        name = request.data.get('name')
        if not name:
            return Response({'success': False, 'error': 'Missing name'}, status=400)
        preset = {
            'name': name,
            'position': request.data.get('position', 'bottom-right'),
            'opacity': int(request.data.get('opacity', '40')),
            'scale': int(request.data.get('scale', '25')),
            'text': request.data.get('text', '')
        }
        from .auth_utils import get_client, MONGO_DB_NAME
        col = get_client()[MONGO_DB_NAME]["presets"]
        col.update_one({'name': name}, {'$set': preset}, upsert=True)
        return Response({'success': True})
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=500)

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
@csrf_exempt
def api_decrypt(request):
    """API endpoint for revealing and decrypting messages"""
    try:
        keyword = request.data.get('keyword')
        image = request.FILES.get('image')
        
        if not all([keyword, image]):
            return Response({
                'success': False,
                'error': 'Missing required fields: keyword or image'
            }, status=400)
        
        # Save uploaded image
        image_path = os.path.join(MEDIA_PATH, image.name)
        with open(image_path, 'wb+') as dest:
            for chunk in image.chunks():
                dest.write(chunk)
        
        # Reveal hidden text
        hidden_text = stego.reveal_text_from_image(image_path)
        
        # Decrypt the message
        dec_msg = aes_crypto.decrypt_message(hidden_text, keyword)
        
        # Log the event
        _u = get_user_from_request(request)
        _uname = (_u.get('name') or _u.get('email')) if _u else 'Anonymous'
        logger.log_event(_uname, "Reveal & Decrypt", f"Message revealed from {image_path}")
        
        # Return success response
        return Response({
            'success': True,
            'message': dec_msg
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=500)

@api_view(['GET'])
def api_logs(request):
    """API endpoint for getting forensic logs"""
    try:
        from .auth_utils import get_client, MONGO_DB_NAME
        try:
            col = get_client()[MONGO_DB_NAME]["forensic_logs"]
            docs = list(col.find({}).sort("Timestamp", -1))
            logs = []
            for d in docs:
                item = dict(d)
                if "_id" in item:
                    item["id"] = str(item.pop("_id"))
                for k in ("Timestamp",):
                    v = item.get(k)
                    # Accept ISO strings as-is
                    if hasattr(v, 'isoformat'):
                        try:
                            item[k] = v.isoformat()
                        except Exception:
                            pass
                logs.append(item)
        except Exception:
            import pandas as pd
            if os.path.exists("forensic_logs.csv"):
                df = pd.read_csv("forensic_logs.csv")
                logs = df.to_dict('records')
            else:
                logs = []
        return Response({'success': True, 'logs': logs})
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=500)
