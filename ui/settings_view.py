import os
import webbrowser
import customtkinter as ctk
from tkinter import filedialog
from config import (
    BASE_DIR, DEFAULT_OUTPUT_DIR, save_config, save_preferences,
    is_aria2_available, save_ytdlp_channel, load_ytdlp_channel,
    save_proxy, load_proxy, save_clipboard_monitor, load_clipboard_monitor,
    save_organize_by_platform, load_organize_by_platform,
    save_pixiv_session, load_pixiv_session, load_pixiv_account_name, save_pixiv_account_name,
    save_bilibili_session, load_bilibili_session, load_bilibili_account_name, save_bilibili_account_name
)
from engines.pixiv import verify_pixiv_session, login_pixiv_via_browser
from engines.bilibili import verify_bilibili_session, login_bilibili_via_browser
from downloader import get_local_ytdlp_version
from ui.widgets import ThemedDropdown
from ui.constants import APP_VERSION, THEME


def build_settings_view(app, parent):
    """
    Membangun tampilan Pengaturan & Tentang Aplikasi (inline tab, bukan popup).
    """
    settings_view = ctk.CTkFrame(parent, fg_color=THEME["card_bg"], corner_radius=14)

    sv_scroll = ctk.CTkScrollableFrame(settings_view, fg_color="transparent")
    sv_scroll.pack(fill="both", expand=True, padx=16, pady=16)

    # ══ HEADER ════════════════════════════════════════════════════════
    hdr = ctk.CTkFrame(sv_scroll, fg_color="transparent")
    hdr.pack(fill="x", pady=(0, 14))

    ctk.CTkLabel(
        hdr, text="Pengaturan & Tentang",
        font=ctk.CTkFont(family="Inter", size=16, weight="bold"), text_color=THEME["text_title"]
    ).pack(side="left")

    ver_badge = ctk.CTkFrame(hdr, fg_color="#1E1B4B", corner_radius=6)
    ver_badge.pack(side="right")
    ctk.CTkLabel(
        ver_badge, text=f"v{APP_VERSION}", font=ctk.CTkFont(size=10, weight="bold"),
        text_color="#818CF8"
    ).pack(padx=8, pady=3)

    # ══ SECTION 1: FOLDER OUTPUT ══════════════════════════════════════
    sec1 = ctk.CTkFrame(sv_scroll, fg_color=THEME["card_inner"], corner_radius=10)
    sec1.pack(fill="x", pady=(0, 10))
    s1_in = ctk.CTkFrame(sec1, fg_color="transparent")
    s1_in.pack(fill="x", padx=14, pady=12)

    ctk.CTkLabel(
        s1_in, text="FOLDER PENYIMPANAN UTAMA",
        font=ctk.CTkFont(size=10, weight="bold"), text_color=THEME["text_dim"]
    ).pack(anchor="w", pady=(0, 6))

    path_row = ctk.CTkFrame(s1_in, fg_color="transparent")
    path_row.pack(fill="x")

    app.settings_path_entry = ctk.CTkEntry(
        path_row, textvariable=app.custom_output_path_var, height=36, corner_radius=8,
        border_color=THEME["border_light"], fg_color="#0A0B12", text_color=THEME["text_body"],
        font=ctk.CTkFont(size=11)
    )
    app.settings_path_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

    ctk.CTkButton(
        path_row, text="Pilih Folder", width=100, height=36, corner_radius=8,
        fg_color=THEME["accent_indigo"], hover_color=THEME["accent_indigo_hover"],
        font=ctk.CTkFont(size=11, weight="bold"),
        command=app.select_folder
    ).pack(side="left", padx=(0, 4))

    ctk.CTkButton(
        path_row, text="Buka", width=60, height=36, corner_radius=8,
        fg_color="#1E2032", hover_color="#2B2E45",
        font=ctk.CTkFont(size=11), command=app.open_folder
    ).pack(side="left")

    app.organize_by_platform_switch = ctk.CTkSwitch(
        s1_in,
        text="Kelompokkan unduhan ke folder platform (Mavdown_YouTube, Mavdown_Douyin, dll.)",
        variable=app.organize_by_platform_var,
        font=ctk.CTkFont(size=11, weight="bold"),
        text_color=THEME["text_title"],
        progress_color=THEME["accent_emerald"],
        command=lambda: _on_organize_platform_toggle(app)
    )
    app.organize_by_platform_switch.pack(anchor="w", pady=(10, 2))

    ctk.CTkLabel(
        s1_in,
        text="Video dan audio disimpan langsung di dalam folder platform (misal: Downloads/Mavdown_Douyin/video.mp4). Untuk album slide/foto dibuatkan subfolder khusus sesuai judulnya.",
        font=ctk.CTkFont(size=10), text_color=THEME["text_dim"], wraplength=600, justify="left"
    ).pack(anchor="w", pady=(0, 0))

    # ══ SECTION 2: BROWSER COOKIE ═════════════════════════════════════
    sec2 = ctk.CTkFrame(sv_scroll, fg_color=THEME["card_inner"], corner_radius=10)
    sec2.pack(fill="x", pady=(0, 10))
    s2_in = ctk.CTkFrame(sec2, fg_color="transparent")
    s2_in.pack(fill="x", padx=14, pady=12)

    ctk.CTkLabel(
        s2_in, text="IMPOR COOKIE BROWSER (BYPASS LOGIN & ANTI-BOT)",
        font=ctk.CTkFont(size=10, weight="bold"), text_color=THEME["text_dim"]
    ).pack(anchor="w", pady=(0, 6))

    cookie_row = ctk.CTkFrame(s2_in, fg_color="transparent")
    cookie_row.pack(fill="x", pady=(0, 4))

    cookie_opts = ["Tidak Ada", "Chrome", "Firefox", "Edge", "Brave", "Opera", "Vivaldi"]
    current_cookie = app.browser_cookie_var.get()
    display_cookie = current_cookie.capitalize() if current_cookie else "Tidak Ada"

    app.settings_cookie_menu = ThemedDropdown(
        cookie_row,
        values=cookie_opts,
        default_value=display_cookie,
        height=38,
        command=lambda val: _on_cookie_change(app, val)
    )
    app.settings_cookie_menu.pack(side="left", fill="x", expand=True)

    ctk.CTkLabel(
        s2_in,
        text="Berguna jika mengunduh konten privat / restricted yang membutuhkan sesi login aktif di browser.",
        font=ctk.CTkFont(size=10), text_color=THEME["text_dim"], wraplength=600, justify="left"
    ).pack(anchor="w", pady=(6, 0))

    # ══ SECTION 2B: PEMANTAU PAPAN KLIP (AUTO CLIPBOARD) ══════════════
    sec_clip = ctk.CTkFrame(sv_scroll, fg_color=THEME["card_inner"], corner_radius=10)
    sec_clip.pack(fill="x", pady=(0, 10))
    s_clip_in = ctk.CTkFrame(sec_clip, fg_color="transparent")
    s_clip_in.pack(fill="x", padx=14, pady=12)

    ctk.CTkLabel(
        s_clip_in, text="PEMANTAU PAPAN KLIP (AUTO-DETECT CLIPBOARD)",
        font=ctk.CTkFont(size=10, weight="bold"), text_color=THEME["text_dim"]
    ).pack(anchor="w", pady=(0, 6))

    clip_row = ctk.CTkFrame(s_clip_in, fg_color="transparent")
    clip_row.pack(fill="x")

    ctk.CTkLabel(
        clip_row,
        text="Otomatis mendeteksi tautan media saat disalin di browser dan memuatnya ke Studio.",
        font=ctk.CTkFont(size=11), text_color=THEME["text_muted"], anchor="w", justify="left",
        wraplength=480
    ).pack(side="left", fill="x", expand=True)

    def _on_clip_toggle():
        val = app.clipboard_monitor_var.get()
        save_clipboard_monitor(val)
        status_str = "diaktifkan" if val else "dinonaktifkan"
        app.show_toast(f"Pemantau papan klip {status_str}.", "info")

    clip_switch = ctk.CTkSwitch(
        clip_row, text="", variable=app.clipboard_monitor_var,
        command=_on_clip_toggle,
        progress_color=THEME["accent_emerald"], button_color="#FFFFFF"
    )
    clip_switch.pack(side="right")

    # ══ SECTION 2C: PROXY JARINGAN ════════════════════════════════════
    sec_proxy = ctk.CTkFrame(sv_scroll, fg_color=THEME["card_inner"], corner_radius=10)
    sec_proxy.pack(fill="x", pady=(0, 10))
    s_proxy_in = ctk.CTkFrame(sec_proxy, fg_color="transparent")
    s_proxy_in.pack(fill="x", padx=14, pady=12)

    ctk.CTkLabel(
        s_proxy_in, text="PROXY JARINGAN (BYPASS BLOKIR ISP / GEO-RESTRICTION)",
        font=ctk.CTkFont(size=10, weight="bold"), text_color=THEME["text_dim"]
    ).pack(anchor="w", pady=(0, 6))

    proxy_row = ctk.CTkFrame(s_proxy_in, fg_color="transparent")
    proxy_row.pack(fill="x")

    app.settings_proxy_entry = ctk.CTkEntry(
        proxy_row, textvariable=app.proxy_var, placeholder_text="Contoh: http://127.0.0.1:7890 atau socks5://127.0.0.1:1080",
        height=36, corner_radius=8,
        border_color=THEME["border_light"], fg_color="#0A0B12", text_color=THEME["text_body"],
        font=ctk.CTkFont(size=11)
    )
    app.settings_proxy_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

    def _on_save_proxy():
        p_val = app.proxy_var.get().strip()
        save_proxy(p_val)
        if p_val:
            app.show_toast(f"Proxy disimpan: {p_val}", "success")
        else:
            app.show_toast("Proxy dikosongkan (Koneksi langsung).", "info")

    ctk.CTkButton(
        proxy_row, text="Simpan Proxy", width=110, height=36, corner_radius=8,
        fg_color=THEME["accent_indigo"], hover_color=THEME["accent_indigo_hover"],
        font=ctk.CTkFont(size=11, weight="bold"),
        command=_on_save_proxy
    ).pack(side="left")

    # ══ SECTION 2D: SESI AKUN PIXIV (RESTRICTED & R-18) ══════════════
    app.sec_pixiv = ctk.CTkFrame(sv_scroll, fg_color=THEME["card_inner"], corner_radius=10)
    app.sec_pixiv.pack(fill="x", pady=(0, 10))
    s_pix_in = ctk.CTkFrame(app.sec_pixiv, fg_color="transparent")
    s_pix_in.pack(fill="x", padx=14, pady=12)

    ctk.CTkLabel(
        s_pix_in, text="SESI AKUN PIXIV (AKSES KONTEN RESTRICTED & R-18)",
        font=ctk.CTkFont(size=10, weight="bold"), text_color=THEME["text_dim"]
    ).pack(anchor="w", pady=(0, 6))

    pix_row = ctk.CTkFrame(s_pix_in, fg_color="transparent")
    pix_row.pack(fill="x", pady=(0, 6))

    app.settings_pixiv_entry = ctk.CTkEntry(
        pix_row, textvariable=app.pixiv_session_var, placeholder_text="Tempel nilai cookie PHPSESSID Pixiv di sini...",
        height=36, corner_radius=8, show="*",
        border_color=THEME["border_light"], fg_color="#0A0B12", text_color=THEME["text_body"],
        font=ctk.CTkFont(size=11)
    )
    app.settings_pixiv_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

    def _toggle_pixiv_mask():
        if app.settings_pixiv_entry.cget("show") == "*":
            app.settings_pixiv_entry.configure(show="")
            pix_show_btn.configure(text="Sembunyikan")
        else:
            app.settings_pixiv_entry.configure(show="*")
            pix_show_btn.configure(text="Lihat")

    pix_show_btn = ctk.CTkButton(
        pix_row, text="Lihat", width=64, height=36, corner_radius=8,
        fg_color="#1E2032", hover_color="#2B2E45", font=ctk.CTkFont(size=11),
        command=_toggle_pixiv_mask
    )
    pix_show_btn.pack(side="left", padx=(0, 6))

    app.pixiv_save_btn = ctk.CTkButton(
        pix_row, text="Simpan & Cek", width=100, height=36, corner_radius=8,
        fg_color=THEME["accent_indigo"], hover_color=THEME["accent_indigo_hover"],
        font=ctk.CTkFont(size=11, weight="bold"),
        command=lambda: _on_save_pixiv_session(app)
    )
    app.pixiv_save_btn.pack(side="left", padx=(0, 6))

    app.pixiv_login_btn = ctk.CTkButton(
        pix_row, text="Login Browser", width=110, height=36, corner_radius=8,
        fg_color=THEME["accent_emerald"], hover_color=THEME["accent_emerald_hover"],
        font=ctk.CTkFont(size=11, weight="bold"),
        command=lambda: _on_browser_login_pixiv(app)
    )
    app.pixiv_login_btn.pack(side="left", padx=(0, 6))

    ctk.CTkButton(
        pix_row, text="Hapus", width=60, height=36, corner_radius=8,
        fg_color="#27131B", hover_color="#451824", text_color="#F87171",
        font=ctk.CTkFont(size=11, weight="bold"),
        command=lambda: _on_clear_pixiv_session(app)
    ).pack(side="left")

    cached_pix_acc = load_pixiv_account_name()
    if cached_pix_acc:
        init_status = f"Status: Terhubung ({cached_pix_acc})"
    else:
        init_status = "Status: Sesi Tersimpan" if app.pixiv_session_var.get() else "Status: Belum Terhubung (Sesi Kosong)"
    init_color = THEME["accent_emerald"] if app.pixiv_session_var.get() else THEME["text_dim"]
    app.pixiv_status_label = ctk.CTkLabel(
        s_pix_in,
        text=init_status,
        font=ctk.CTkFont(size=10, weight="bold"),
        text_color=init_color,
        anchor="w", justify="left"
    )
    app.pixiv_status_label.pack(anchor="w", pady=(2, 4))

    ctk.CTkLabel(
        s_pix_in,
        text="Diperlukan untuk membuka karya R-18, R-18G, atau members-only. Anda dapat mengklik tombol 'Login Browser' untuk masuk secara langsung via browser Mavdown, atau menempelkan nilai PHPSESSID secara manual. Sesi disimpan secara lokal tanpa menyimpan email atau kata sandi.",
        font=ctk.CTkFont(size=10), text_color=THEME["text_dim"], wraplength=600, justify="left"
    ).pack(anchor="w", pady=(0, 0))

    # ══ SECTION 2E: SESI AKUN BILIBILI (1080P FHD / 4K) ══════════════
    app.sec_bilibili = ctk.CTkFrame(sv_scroll, fg_color=THEME["card_inner"], corner_radius=10)
    app.sec_bilibili.pack(fill="x", pady=(0, 10))
    s_bili_in = ctk.CTkFrame(app.sec_bilibili, fg_color="transparent")
    s_bili_in.pack(fill="x", padx=14, pady=12)

    ctk.CTkLabel(
        s_bili_in, text="SESI AKUN BILIBILI (KUALITAS 1080P FHD / 60FPS / 4K)",
        font=ctk.CTkFont(size=10, weight="bold"), text_color=THEME["text_dim"]
    ).pack(anchor="w", pady=(0, 6))

    bili_row = ctk.CTkFrame(s_bili_in, fg_color="transparent")
    bili_row.pack(fill="x", pady=(0, 6))

    app.settings_bilibili_entry = ctk.CTkEntry(
        bili_row, textvariable=app.bilibili_session_var, placeholder_text="Tempel nilai cookie SESSDATA Bilibili di sini...",
        height=36, corner_radius=8, show="*",
        border_color=THEME["border_light"], fg_color="#0A0B12", text_color=THEME["text_body"],
        font=ctk.CTkFont(size=11)
    )
    app.settings_bilibili_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

    def _toggle_bilibili_mask():
        if app.settings_bilibili_entry.cget("show") == "*":
            app.settings_bilibili_entry.configure(show="")
            bili_show_btn.configure(text="Sembunyikan")
        else:
            app.settings_bilibili_entry.configure(show="*")
            bili_show_btn.configure(text="Lihat")

    bili_show_btn = ctk.CTkButton(
        bili_row, text="Lihat", width=64, height=36, corner_radius=8,
        fg_color="#1E2032", hover_color="#2B2E45", font=ctk.CTkFont(size=11),
        command=_toggle_bilibili_mask
    )
    bili_show_btn.pack(side="left", padx=(0, 6))

    app.bilibili_save_btn = ctk.CTkButton(
        bili_row, text="Simpan & Cek", width=100, height=36, corner_radius=8,
        fg_color=THEME["accent_indigo"], hover_color=THEME["accent_indigo_hover"],
        font=ctk.CTkFont(size=11, weight="bold"),
        command=lambda: _on_save_bilibili_session(app)
    )
    app.bilibili_save_btn.pack(side="left", padx=(0, 6))

    app.bilibili_login_btn = ctk.CTkButton(
        bili_row, text="Login Browser", width=110, height=36, corner_radius=8,
        fg_color=THEME["accent_emerald"], hover_color=THEME["accent_emerald_hover"],
        font=ctk.CTkFont(size=11, weight="bold"),
        command=lambda: _on_browser_login_bilibili(app)
    )
    app.bilibili_login_btn.pack(side="left", padx=(0, 6))

    ctk.CTkButton(
        bili_row, text="Hapus", width=60, height=36, corner_radius=8,
        fg_color="#27131B", hover_color="#451824", text_color="#F87171",
        font=ctk.CTkFont(size=11, weight="bold"),
        command=lambda: _on_clear_bilibili_session(app)
    ).pack(side="left")

    cached_bili_acc = load_bilibili_account_name()
    if cached_bili_acc:
        init_bili_status = f"Status: Terhubung ({cached_bili_acc})"
    else:
        init_bili_status = "Status: Sesi Tersimpan" if app.bilibili_session_var.get() else "Status: Belum Terhubung (Sesi Kosong)"
    init_bili_color = THEME["accent_emerald"] if app.bilibili_session_var.get() else THEME["text_dim"]
    app.bilibili_status_label = ctk.CTkLabel(
        s_bili_in,
        text=init_bili_status,
        font=ctk.CTkFont(size=10, weight="bold"),
        text_color=init_bili_color,
        anchor="w", justify="left"
    )
    app.bilibili_status_label.pack(anchor="w", pady=(2, 4))

    ctk.CTkLabel(
        s_bili_in,
        text="Membuka akses unduhan stream 1080p FHD (Quality 80), 60fps, dan 4K tanpa watermark. Klik 'Login Browser' untuk masuk secara langsung (bisa scan QR via aplikasi Bilibili ponsel), atau tempel nilai cookie SESSDATA secara manual. Sesi disimpan secara lokal di perangkat Anda.",
        font=ctk.CTkFont(size=10), text_color=THEME["text_dim"], wraplength=600, justify="left"
    ).pack(anchor="w", pady=(0, 0))

    # ══ SECTION 3: RESET PREFERENCES ══════════════════════════════════
    sec3 = ctk.CTkFrame(sv_scroll, fg_color=THEME["card_inner"], corner_radius=10)
    sec3.pack(fill="x", pady=(0, 10))
    s3_in = ctk.CTkFrame(sec3, fg_color="transparent")
    s3_in.pack(fill="x", padx=14, pady=12)

    ctk.CTkLabel(
        s3_in, text="MANAJEMEN PREFERENSI",
        font=ctk.CTkFont(size=10, weight="bold"), text_color=THEME["text_dim"]
    ).pack(anchor="w", pady=(0, 6))

    pref_row = ctk.CTkFrame(s3_in, fg_color="transparent")
    pref_row.pack(fill="x")

    ctk.CTkLabel(
        pref_row,
        text="Kembalikan semua pengaturan format, codec, resolusi, dan opsi unduhan ke nilai default.",
        font=ctk.CTkFont(size=11), text_color=THEME["text_muted"], anchor="w", justify="left",
        wraplength=500
    ).pack(side="left", fill="x", expand=True)

    ctk.CTkButton(
        pref_row, text="Reset ke Default", width=130, height=32, corner_radius=6,
        fg_color="#1E2030", hover_color="#2B2E45", text_color=THEME["accent_rose"],
        font=ctk.CTkFont(size=11, weight="bold"),
        command=lambda: _reset_prefs(app)
    ).pack(side="right")

    # ══ SECTION 4: UPDATE YT-DLP ══════════════════════════════════════
    sec4 = ctk.CTkFrame(sv_scroll, fg_color=THEME["card_inner"], corner_radius=10)
    sec4.pack(fill="x", pady=(0, 10))
    s4_in = ctk.CTkFrame(sec4, fg_color="transparent")
    s4_in.pack(fill="x", padx=14, pady=12)

    # Header with version badge
    s4_hdr = ctk.CTkFrame(s4_in, fg_color="transparent")
    s4_hdr.pack(fill="x", pady=(0, 8))

    ctk.CTkLabel(
        s4_hdr, text="PEMBARUAN ENGINE (YT-DLP)",
        font=ctk.CTkFont(size=10, weight="bold"), text_color=THEME["text_dim"]
    ).pack(side="left")

    local_ytdlp_ver = get_local_ytdlp_version() or "Belum Terpasang"
    ver_box = ctk.CTkFrame(s4_hdr, fg_color="#181B2E", corner_radius=6)
    ver_box.pack(side="right")
    ctk.CTkLabel(
        ver_box, text="Versi Terpasang:", font=ctk.CTkFont(size=10),
        text_color=THEME["text_dim"]
    ).pack(side="left", padx=(8, 4), pady=2)
    app.settings_ytdlp_ver_label = ctk.CTkLabel(
        ver_box, text=f"v{local_ytdlp_ver}",
        font=ctk.CTkFont(size=10, weight="bold"), text_color="#818CF8"
    )
    app.settings_ytdlp_ver_label.pack(side="left", padx=(0, 8), pady=2)

    # Description
    ctk.CTkLabel(
        s4_in,
        text="Pilih channel rilis engine yt-dlp yang ingin digunakan, lalu klik tombol update untuk memperbarui executable biner.",
        font=ctk.CTkFont(size=11), text_color=THEME["text_muted"], anchor="w", justify="left",
        wraplength=620
    ).pack(fill="x", pady=(0, 10))

    # Channel Selector Card
    ch_frame = ctk.CTkFrame(s4_in, fg_color="#0D0E1A", border_width=1, border_color=THEME["border_light"], corner_radius=8)
    ch_frame.pack(fill="x", pady=(0, 10))
    ch_inner = ctk.CTkFrame(ch_frame, fg_color="transparent")
    ch_inner.pack(fill="x", padx=12, pady=10)

    ctk.CTkLabel(
        ch_inner, text="PILIH CHANNEL RILIS",
        font=ctk.CTkFont(size=10, weight="bold"), text_color=THEME["text_dim"]
    ).pack(anchor="w", pady=(0, 6))

    current_ch = app.ytdlp_channel_var.get().lower()
    ch_display = "Versi Nightly" if current_ch == "nightly" else "Versi Stable"

    ch_hint_label = ctk.CTkLabel(
        ch_inner, text="", font=ctk.CTkFont(size=10),
        text_color=THEME["text_dim"], wraplength=620, justify="left", anchor="w"
    )

    def _update_channel_hint(val: str):
        if "nightly" in val.lower():
            ch_hint_label.configure(
                text="Channel Nightly: Build harian otomatis terbaru langsung dari commit developer yt-dlp. Sangat direkomendasikan jika situs video (YouTube, TikTok, dll.) baru saja memperbarui algoritma dan versi stable belum merilis patch.",
                text_color="#FBBF24"
            )
        else:
            ch_hint_label.configure(
                text="Channel Stable: Versi rilis berkala resmi yang telah melalui pengujian stabil, direkomendasikan untuk pemakaian harian.",
                text_color=THEME["text_dim"]
            )

    def _on_channel_select(selected_val: str):
        ch = "nightly" if "nightly" in selected_val.lower() else "stable"
        app.ytdlp_channel_var.set(ch)
        save_ytdlp_channel(ch)
        _update_channel_hint(selected_val)
        app.show_toast(f"Channel update diatur ke {ch.capitalize()}.", "info")

    app.ytdlp_channel_seg = ctk.CTkSegmentedButton(
        ch_inner,
        values=["Versi Stable", "Versi Nightly"],
        height=32,
        font=ctk.CTkFont(family="Inter", size=11, weight="bold"),
        fg_color="#090A12",
        selected_color=THEME["accent_indigo"],
        selected_hover_color=THEME["accent_indigo_hover"],
        unselected_color="#181A2A",
        unselected_hover_color="#25283C",
        text_color="#FFFFFF",
        command=_on_channel_select
    )
    app.ytdlp_channel_seg.set(ch_display)
    app.ytdlp_channel_seg.pack(fill="x", pady=(0, 6))

    ch_hint_label.pack(fill="x")
    _update_channel_hint(ch_display)

    # Action Row
    act_row = ctk.CTkFrame(s4_in, fg_color="transparent")
    act_row.pack(fill="x")

    ctk.CTkLabel(
        act_row,
        text="Proses unduhan dan verifikasi integritas biner akan dicatat langsung di tab Konsol Log.",
        font=ctk.CTkFont(size=10), text_color=THEME["text_dim"], anchor="w"
    ).pack(side="left", fill="x", expand=True)

    app.settings_update_btn = ctk.CTkButton(
        act_row, text="Update yt-dlp", width=140, height=34, corner_radius=6,
        fg_color=THEME["accent_amber"], hover_color=THEME["accent_amber_hover"],
        text_color="#FFFFFF", font=ctk.CTkFont(size=11, weight="bold"),
        command=app.on_update
    )
    app.settings_update_btn.pack(side="right")

    # ══ SECTION 5: TENTANG PROYEK ═════════════════════════════════════
    sec5 = ctk.CTkFrame(sv_scroll, fg_color=THEME["card_inner"], corner_radius=10)
    sec5.pack(fill="x", pady=(0, 10))
    s5_in = ctk.CTkFrame(sec5, fg_color="transparent")
    s5_in.pack(fill="x", padx=14, pady=14)

    ctk.CTkLabel(
        s5_in, text="TENTANG PROYEK",
        font=ctk.CTkFont(size=10, weight="bold"), text_color=THEME["text_dim"]
    ).pack(anchor="w", pady=(0, 10))

    # App Identity
    brand_row = ctk.CTkFrame(s5_in, fg_color="transparent")
    brand_row.pack(fill="x", pady=(0, 10))

    try:
        from PIL import Image
        logo_path = os.path.join(BASE_DIR, "assets", "mavdown_logo.png")
        if os.path.exists(logo_path):
            img_raw = Image.open(logo_path)
            logo_ctk = ctk.CTkImage(light_image=img_raw, dark_image=img_raw, size=(48, 48))
            ctk.CTkLabel(brand_row, image=logo_ctk, text="").pack(side="left", padx=(0, 14))
    except Exception:
        pass

    brand_info = ctk.CTkFrame(brand_row, fg_color="transparent")
    brand_info.pack(side="left", fill="y")
    ctk.CTkLabel(
        brand_info, text="Maven Downloader (Mavdown)",
        font=ctk.CTkFont(family="Inter", size=15, weight="bold"), text_color=THEME["text_title"]
    ).pack(anchor="w")
    ctk.CTkLabel(
        brand_info, text=f"Versi {APP_VERSION}  --  Multi-Tier Engine Architecture",
        font=ctk.CTkFont(size=11), text_color=THEME["text_muted"]
    ).pack(anchor="w")
    ctk.CTkLabel(
        brand_info, text="Dikembangkan oleh SayMaven",
        font=ctk.CTkFont(size=11), text_color=THEME["text_dim"]
    ).pack(anchor="w", pady=(2, 0))

    # Divider
    ctk.CTkFrame(s5_in, height=1, fg_color=THEME["border"]).pack(fill="x", pady=(6, 10))

    # Info Grid
    info_data = [
        ("Repositori", "github.com/SayMaven/mavdown"),
        ("Lisensi", "MIT License -- Copyright (c) 2026 SayMaven"),
        ("Engine Tier 1", "REST Scraper (TikTok, Douyin, Instagram, Twitter/X, Pinterest, Facebook, Bilibili)"),
        ("Engine Tier 2", "yt-dlp + aria2c + ffmpeg + node.js anti-bot solver"),
        ("Framework UI", f"CustomTkinter (Python {os.sys.version.split()[0]})"),
        ("Akselerator", f"aria2c 16-thread {'(Tersedia)' if is_aria2_available() else '(Tidak ditemukan)'}"),
    ]

    for label, value in info_data:
        row = ctk.CTkFrame(s5_in, fg_color="transparent")
        row.pack(fill="x", pady=2)
        ctk.CTkLabel(
            row, text=f"{label}:", width=120,
            font=ctk.CTkFont(size=11, weight="bold"), text_color=THEME["text_muted"], anchor="w"
        ).pack(side="left")
        ctk.CTkLabel(
            row, text=value,
            font=ctk.CTkFont(size=11), text_color=THEME["text_body"], anchor="w",
            wraplength=550, justify="left"
        ).pack(side="left", fill="x", expand=True)

    # Divider
    ctk.CTkFrame(s5_in, height=1, fg_color=THEME["border"]).pack(fill="x", pady=(10, 10))

    # Action Buttons
    link_row = ctk.CTkFrame(s5_in, fg_color="transparent")
    link_row.pack(fill="x")

    ctk.CTkButton(
        link_row, text="Buka GitHub Repository", width=180, height=32, corner_radius=6,
        fg_color="#1E2032", hover_color="#2B2E45", text_color=THEME["text_accent"],
        font=ctk.CTkFont(size=11, weight="bold"),
        command=lambda: webbrowser.open("https://github.com/SayMaven/mavdown")
    ).pack(side="left", padx=(0, 8))

    ctk.CTkButton(
        link_row, text="Laporkan Bug", width=120, height=32, corner_radius=6,
        fg_color="#1E2032", hover_color="#2B2E45", text_color=THEME["text_muted"],
        font=ctk.CTkFont(size=11),
        command=lambda: webbrowser.open("https://github.com/SayMaven/mavdown/issues")
    ).pack(side="left")

    return settings_view


def _on_cookie_change(app, value: str):
    """Handler perubahan dropdown cookie browser."""
    cookie = "" if value == "Tidak Ada" else value.lower()
    app.browser_cookie_var.set(cookie)
    save_config(path=app.custom_output_path_var.get(), browser_cookie=cookie)
    app.show_toast("Cookie browser diperbarui.", "success")


def _on_organize_platform_toggle(app):
    """Handler perubahan toggle pengelompokan folder per layanan."""
    val = app.organize_by_platform_var.get()
    save_organize_by_platform(val)
    msg = "Pengelompokan folder per layanan diaktifkan." if val else "Pengelompokan folder per layanan dinonaktifkan."
    app.show_toast(msg, "info")


def _on_save_pixiv_session(app):
    """Handler simpan dan verifikasi sesi Pixiv."""
    session_val = app.pixiv_session_var.get().strip()
    if not session_val:
        app.show_toast("Sesi Pixiv tidak boleh kosong.", "warning")
        return

    app.pixiv_save_btn.configure(state="disabled", text="Memeriksa...")
    app.pixiv_status_label.configure(text="Status: Memverifikasi sesi...", text_color=THEME["text_muted"])

    def _verify_thread():
        is_valid, user_info = verify_pixiv_session(session_val)
        def _update_ui():
            app.pixiv_save_btn.configure(state="normal", text="Simpan & Cek")
            if is_valid:
                save_pixiv_session(session_val)
                save_pixiv_account_name(user_info)
                app.pixiv_status_label.configure(
                    text=f"Status: Terhubung ({user_info})",
                    text_color=THEME["accent_emerald"]
                )
                app.show_toast(f"Sesi Pixiv berhasil terhubung: {user_info}", "success")
            else:
                app.pixiv_status_label.configure(
                    text=f"Status: {user_info}",
                    text_color="#EF4444"
                )
                app.show_toast("Sesi Pixiv tidak valid atau kadaluarsa.", "error")

        app.after(0, _update_ui)

    import threading
    threading.Thread(target=_verify_thread, daemon=True).start()


def _on_browser_login_pixiv(app):
    """Handler login Pixiv interaktif via browser isolated Mavdown."""
    import threading

    app.pixiv_login_btn.configure(state="disabled", text="Membuka Browser...")
    app.pixiv_status_label.configure(
        text="Status: Membuka jendela login browser...",
        text_color=THEME["text_muted"]
    )

    def _status_update(msg: str):
        def _update():
            app.pixiv_status_label.configure(text=f"Status: {msg}", text_color=THEME["text_muted"])
            if "login" in msg.lower() and "terdeteksi" not in msg.lower():
                app.pixiv_login_btn.configure(text="Menunggu Login...")
        app.after(0, _update)

    def _worker():
        ok, result = login_pixiv_via_browser(status_callback=_status_update)

        def _on_finish():
            app.pixiv_login_btn.configure(state="normal", text="Login Browser")
            if ok:
                app.pixiv_session_var.set(result)
                app.show_toast("Login berhasil! Memverifikasi sesi...", "info")
                _on_save_pixiv_session(app)
            else:
                app.pixiv_status_label.configure(
                    text=f"Status: {result}",
                    text_color="#EF4444"
                )
                app.show_toast(result, "warning")

        app.after(0, _on_finish)

    threading.Thread(target=_worker, daemon=True).start()


def _on_clear_pixiv_session(app):
    """Handler hapus sesi Pixiv tersimpan."""
    app.pixiv_session_var.set("")
    save_pixiv_session("")
    app.pixiv_status_label.configure(
        text="Status: Belum Terhubung (Sesi Kosong)",
        text_color=THEME["text_dim"]
    )
    app.show_toast("Sesi Pixiv berhasil dihapus.", "info")


def _on_save_bilibili_session(app):
    """Handler simpan dan verifikasi sesi Bilibili."""
    session_val = app.bilibili_session_var.get().strip()
    if not session_val:
        app.show_toast("Sesi Bilibili tidak boleh kosong.", "warning")
        return

    app.bilibili_save_btn.configure(state="disabled", text="Memeriksa...")
    app.bilibili_status_label.configure(text="Status: Memverifikasi sesi...", text_color=THEME["text_muted"])

    def _verify_thread():
        is_valid, user_info = verify_bilibili_session(session_val)
        def _update_ui():
            app.bilibili_save_btn.configure(state="normal", text="Simpan & Cek")
            if is_valid:
                save_bilibili_session(session_val)
                save_bilibili_account_name(user_info)
                app.bilibili_status_label.configure(
                    text=f"Status: Terhubung ({user_info})",
                    text_color=THEME["accent_emerald"]
                )
                app.show_toast(f"Sesi Bilibili berhasil terhubung: {user_info}", "success")
            else:
                app.bilibili_status_label.configure(
                    text=f"Status: {user_info}",
                    text_color="#EF4444"
                )
                app.show_toast("Sesi Bilibili tidak valid atau kadaluarsa.", "error")

        app.after(0, _update_ui)

    import threading
    threading.Thread(target=_verify_thread, daemon=True).start()


def _on_browser_login_bilibili(app):
    """Handler login Bilibili interaktif via browser isolated Mavdown."""
    import threading

    app.bilibili_login_btn.configure(state="disabled", text="Membuka Browser...")
    app.bilibili_status_label.configure(
        text="Status: Membuka jendela login browser...",
        text_color=THEME["text_muted"]
    )

    def _status_update(msg: str):
        def _update():
            app.bilibili_status_label.configure(text=f"Status: {msg}", text_color=THEME["text_muted"])
            if "login" in msg.lower() and "terdeteksi" not in msg.lower():
                app.bilibili_login_btn.configure(text="Menunggu Login...")
        app.after(0, _update)

    def _worker():
        ok, result = login_bilibili_via_browser(status_callback=_status_update)

        def _on_finish():
            app.bilibili_login_btn.configure(state="normal", text="Login Browser")
            if ok:
                app.bilibili_session_var.set(result)
                app.show_toast("Login berhasil! Memverifikasi sesi Bilibili...", "info")
                _on_save_bilibili_session(app)
            else:
                app.bilibili_status_label.configure(
                    text=f"Status: {result}",
                    text_color="#EF4444"
                )
                app.show_toast(result, "warning")

        app.after(0, _on_finish)

    threading.Thread(target=_worker, daemon=True).start()


def _on_clear_bilibili_session(app):
    """Handler hapus sesi Bilibili tersimpan."""
    app.bilibili_session_var.set("")
    save_bilibili_session("")
    app.bilibili_status_label.configure(
        text="Status: Belum Terhubung (Sesi Kosong)",
        text_color=THEME["text_dim"]
    )
    app.show_toast("Sesi Bilibili berhasil dihapus.", "info")


def _reset_prefs(app):
    """Reset semua preferensi format ke default pabrik."""
    save_preferences({})
    app._prefs_loading = True
    try:
        app.mode_var.set("video_audio")
        app.mode_segmented.set("Video + Audio")
        app.container_var.set("auto")
        app.video_fmt_segmented.set("Auto")
        app.audio_only_format_var.set("auto")
        app.audio_fmt_segmented.set("Auto")
        app.resolution_var.set("best")
        app.res_segmented.set("Auto")
        app.video_codec_var.set("best")
        app.v_codec_segmented.set("Auto")
        app.audio_codec_var.set("best")
        app.a_codec_segmented.set("Auto")
        app.embed_thumb_var.set(True)
        app.use_aria2_var.set(is_aria2_available())
        app.download_subs_var.set(False)
        app.embed_subs_var.set(False)
        app.download_playlist_var.set(False)
        app.subs_lang_var.set("id,en")
        app.toggle_opts()
    finally:
        app._prefs_loading = False
    app.show_toast("Preferensi direset ke default.", "info")
