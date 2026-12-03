# routes/download_ppt.py

import re

import dropbox
from flask import Blueprint, flash, redirect, request, url_for
from flask_login import current_user, login_required

from caten_music import helper, models

download_ppt_bp = Blueprint('download_ppt_bp', __name__, template_folder='templates')

download_sheet_bp = Blueprint('download_sheet_bp', __name__, template_folder='templates')

dbx = models.get_dbx()


@download_ppt_bp.route('/download/ppt/<sid>')
@login_required
def download_ppt(sid):
    if current_user.is_authenticated:
        current_user.login_update()

    return_url = request.args.get('next')

    try:
        result = dbx.files_get_temporary_link('/CatenMusic_Data/PPT/ppt_' + sid + '.ppt')
        return redirect(result.link), 302

    except Exception:
        pass

    try:
        result = dbx.files_get_temporary_link('/CatenMusic_Data/PPT/ppt_' + sid + '.pptx')
        return redirect(result.link), 302

    except Exception:
        flash('很抱歉，這首歌目前沒有投影片。', 'warning')
        return redirect(return_url if return_url and helper.is_safe_url(return_url) else '/')


@download_sheet_bp.route('/download/sheet/<sid>')
@login_required
def download_sheet(sid):
    if current_user.is_authenticated:
        current_user.login_update()

    return_url = request.args.get('next')

    try:
        result = dbx.files_get_temporary_link('/CatenMusic_Data/Sheet/' + sid + '.pdf')

        return redirect(result.link), 302

    except Exception as no_pdf_error:
        print(no_pdf_error)
        flash('很抱歉，這首歌目前沒有歌譜。', 'warning')
        return redirect(return_url if return_url and helper.is_safe_url(return_url) else '/')


SHEET_MAX_BYTES = 20 * 1024 * 1024


def check_sheet_upload(sid, data):
    """檢查要上傳的樂譜，有問題時回傳錯誤訊息，沒問題回傳 None。"""
    # sid 會組進 Dropbox 路徑，只接受 7 位數字，避免寫到別的位置
    if not re.fullmatch(r'\d{7}', sid):
        return '錯誤的歌曲編號。'
    if not data:
        return '請選擇要上傳的 PDF 檔。'
    if len(data) > SHEET_MAX_BYTES:
        return '檔案太大，上限為 20 MB。'
    if not data.startswith(b'%PDF-'):
        return '只接受 PDF 檔。'
    return None


@download_sheet_bp.route('/admin/upload/sheet/<sid>', methods=['POST'])
@login_required
def upload_sheet(sid):
    current_user.login_update()

    if not current_user.is_manager:
        flash('很抱歉，您並沒有更換歌譜的權限。', 'danger')
        return redirect('/')

    return_url = request.values.get('return_url')
    if return_url and not helper.is_safe_url(return_url):
        return_url = None
    edit_url = url_for('song_edit_bp.edit', sid=sid, next=return_url)

    sheet = request.files.get('sheet')
    data = sheet.read(SHEET_MAX_BYTES + 1) if sheet else b''

    error = check_sheet_upload(sid, data)
    if error:
        flash(error, 'danger')
        return redirect(edit_url)

    try:
        dbx.files_upload(data, '/CatenMusic_Data/Sheet/' + sid + '.pdf', mode=dropbox.files.WriteMode.overwrite)
    except Exception as upload_error:
        print(upload_error)
        flash('上傳歌譜失敗，請洽網站管理員。', 'danger')
        return redirect(edit_url)

    flash('成功更換歌曲 #' + sid + ' 的歌譜', 'success')
    return redirect(edit_url)
