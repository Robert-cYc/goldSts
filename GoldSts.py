import customtkinter as ctk
from functools import partial
from tkinter import messagebox
from datetime import datetime, timedelta
from scraper import GoldScraper
import line_push
import telegram_push
import threading
from PIL import Image, ImageTk
import os
import sys
import tempfile
import atexit
import ctypes


def _windows_set_appusermodel_id():
    """So the taskbar uses this app's icon instead of grouping under python.exe."""
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "GoldSts.GoldPriceViewer.1.0"
        )
    except Exception:
        pass


def _try_remove_file(path):
    try:
        if path and os.path.isfile(path):
            os.remove(path)
    except OSError:
        pass


def _send_hourly_notifications(data):
    line_push.send_price_report(data)
    telegram_push.send_price_report(data)


class GoldApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("即時金價")
        self.geometry("900x600")
        
        # Set theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Set window icon
        self.set_icon()

        self.scraper = GoldScraper()
        
        # Create UI
        self.setup_ui()
        
        # Initial data fetch
        self.refresh_data()

    def set_icon(self):
        """Set title bar and Windows taskbar icon from gold.png."""
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gold.png")
        if not os.path.isfile(icon_path):
            return
        try:
            img = Image.open(icon_path)
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA")

            icon = ImageTk.PhotoImage(img)
            self.iconphoto(True, icon)
            self._icon_ref = icon

            if sys.platform == "win32":
                # Taskbar ignores iconphoto for python.exe; iconbitmap(.ico) fixes it.
                fd, ico_path = tempfile.mkstemp(suffix=".ico")
                os.close(fd)
                ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
                img.save(ico_path, format="ICO", sizes=ico_sizes)
                self.iconbitmap(ico_path)
                atexit.register(_try_remove_file, ico_path)
        except Exception as e:
            print(f"Could not set icon: {e}")

    def setup_ui(self):
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header Frame
        self.header_frame = ctk.CTkFrame(self, height=80, corner_radius=0, fg_color="#1a1a1a")
        self.header_frame.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        
        self.title_label = ctk.CTkLabel(
            self.header_frame, 
            text="黃金回收即時牌價", 
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#cd9623"
        )
        self.title_label.pack(side="left", padx=20, pady=20)

        # Right Header for Status
        self.right_header = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.right_header.pack(side="right", padx=20, pady=10)

        self.time_label = ctk.CTkLabel(
            self.right_header, 
            text="最後更新: --", 
            font=ctk.CTkFont(size=14)
        )
        self.time_label.pack(anchor="e")

        self.auto_update_label = ctk.CTkLabel(
            self.right_header,
            text="下一次更新: --:--",
            font=ctk.CTkFont(size=11),
            text_color="#00e676"
        )
        self.auto_update_label.pack(anchor="e")

        # Main Content Scrollable Frame
        self.content_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
        self.content_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # 1. Today's Quality Price (Card)
        self.quality_frame = self.create_section_title("今日優質回收金價", 0)
        
        self.bar_card = self.PriceCard(self.content_frame, "條塊回收", "--", 1, 0, color="#ff4d4d")
        self.jewelry_card = self.PriceCard(self.content_frame, "飾金回收", "--", 1, 1, color="#ff4d4d")
        self.plat_card = self.PriceCard(self.content_frame, "白金回收", "--", 1, 2, color="#ff4d4d")

        # 2. Official Gold Price
        self.official_gold_title = self.create_section_title("當日黃金牌價", 2)
        
        self.gold_sell_card = self.PriceCard(self.content_frame, "黃金賣出", "--", 3, 0, sub_text="漲跌: --")
        self.gold_buy_card = self.PriceCard(self.content_frame, "黃金買進", "--", 3, 1, sub_text="漲跌: --")

        # 3. Official Platinum Price
        self.official_plat_title = self.create_section_title("當日白金牌價", 4)
        
        self.plat_sell_card = self.PriceCard(self.content_frame, "白金賣出", "--", 5, 0, sub_text="漲跌: --")
        self.plat_buy_card = self.PriceCard(self.content_frame, "白金買進", "--", 5, 1, sub_text="漲跌: --")

        # 4. History (3 Days)
        self.history_title = self.create_section_title("近期黃金牌價走勢 (3日)", 6)
        
        self.history_cards = []
        for i in range(3):
            card = self.PriceCard(self.content_frame, f"歷史日期 {i+1}", "--", 7, i, sub_text="金價: --")
            self.history_cards.append(card)

        # Bottom actions
        self.footer_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.footer_frame.grid(row=2, column=0, pady=20)

        self.refresh_button = ctk.CTkButton(
            self.footer_frame,
            text="手動更新",
            command=self.refresh_data,
            fg_color="#cd9623",
            hover_color="#b0811e",
            width=200,
            height=40,
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.refresh_button.pack(side="left", padx=8)

        self.telegram_button = ctk.CTkButton(
            self.footer_frame,
            text="傳送 Telegram",
            command=self.send_telegram_now,
            fg_color="#2aabee",
            hover_color="#2290c9",
            width=200,
            height=40,
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.telegram_button.pack(side="left", padx=8)

    def create_section_title(self, text, row):
        label = ctk.CTkLabel(
            self.content_frame, 
            text=text, 
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#aaa"
        )
        label.grid(row=row, column=0, columnspan=3, sticky="w", padx=10, pady=(20, 10))
        return label

    class PriceCard(ctk.CTkFrame):
        def __init__(self, master, title, value, row, col, sub_text=None, color="#ffffff"):
            super().__init__(master, fg_color="#2b2b2b", corner_radius=10)
            self.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            
            self.title_label = ctk.CTkLabel(self, text=title, font=ctk.CTkFont(size=14))
            self.title_label.pack(pady=(15, 5))
            
            self.value_label = ctk.CTkLabel(
                self, 
                text=value, 
                font=ctk.CTkFont(size=28, weight="bold"),
                text_color=color
            )
            self.value_label.pack(pady=5)
            
            self.sub_label = None
            if sub_text:
                self.sub_label = ctk.CTkLabel(self, text=sub_text, font=ctk.CTkFont(size=12))
                self.sub_label.pack(pady=(0, 15))
            else:
                # Add padding if no sub_text
                ctk.CTkLabel(self, text="", height=10).pack()

        def update_values(self, value, sub_text=None):
            self.value_label.configure(text=value)
            if self.sub_label and sub_text:
                self.sub_label.configure(text=sub_text)
                # Color based on trend
                if "▲" in sub_text:
                    self.sub_label.configure(text_color="#ff4d4d")
                elif "▼" in sub_text:
                    self.sub_label.configure(text_color="#00e676")
                else:
                    self.sub_label.configure(text_color="#ffffff")

    def update_countdown(self):
        if hasattr(self, '_countdown_id'):
            self.after_cancel(self._countdown_id)
            
        if self.next_update_seconds > 0:
            mins, secs = divmod(self.next_update_seconds, 60)
            self.auto_update_label.configure(text=f"下一次更新: {mins:02d}:{secs:02d}")
            self.next_update_seconds -= 1
            self._countdown_id = self.after(1000, self.update_countdown)
        else:
            self.auto_update_label.configure(text="下一次更新: 00:00")

    def _schedule_next_hourly_update(self):
        """Schedule next auto refresh aligned to the top of the hour."""
        if hasattr(self, "_auto_update_id"):
            self.after_cancel(self._auto_update_id)

        now = datetime.now()
        next_hour = (now + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
        delay_seconds = max(1, int((next_hour - now).total_seconds()))

        self.next_update_seconds = delay_seconds
        self.update_countdown()

        self._auto_update_id = self.after(
            delay_seconds * 1000, partial(self.refresh_data, True)
        )

    def send_telegram_now(self):
        self.telegram_button.configure(state="disabled", text="傳送中…")
        threading.Thread(target=self._fetch_and_send_telegram, daemon=True).start()

    def _fetch_and_send_telegram(self):
        data = self.scraper.fetch_data()
        configured = telegram_push.is_configured()
        ok = False
        if data and configured:
            ok = telegram_push.send_price_report(data)

        def finish():
            self.telegram_button.configure(state="normal", text="傳送 Telegram")
            if not data:
                messagebox.showerror("Telegram", "無法取得牌價資料，請稍後再試。")
                return
            if not configured:
                messagebox.showwarning(
                    "Telegram",
                    "請設定環境變數 TELEGRAM_BOT_TOKEN 與 TELEGRAM_CHAT_ID。",
                )
                return
            if ok:
                messagebox.showinfo("Telegram", "已傳送牌價到 Telegram。")
            else:
                messagebox.showwarning(
                    "Telegram", "傳送失敗，請查看終端機的錯誤訊息。"
                )

        self.after(0, finish)

    def refresh_data(self, hourly_line=False):
        self.refresh_button.configure(state="disabled", text="正在更新...")
        if hasattr(self, '_countdown_id'):
            self.after_cancel(self._countdown_id)
        self.auto_update_label.configure(text="下一次更新: 正在更新...")
        threading.Thread(
            target=self._fetch_and_update, args=(hourly_line,), daemon=True
        ).start()

    def _fetch_and_update(self, hourly_line=False):
        data = self.scraper.fetch_data()
        
        def update_gui():
            if data:
                self.time_label.configure(text=f"最後更新: {data['update_time']}")
                
                # Expan Prices
                self.bar_card.update_values(data['expan_gold']['bar_recall'])
                self.jewelry_card.update_values(data['expan_gold']['jewelry_recall'])
                self.plat_card.update_values(data['expan_gold']['platinum_recall'])
                
                # Official Gold
                self.gold_sell_card.update_values(
                    data['official_gold']['sell'], 
                    f"漲跌: {data['official_gold']['sell_change']}"
                )
                self.gold_buy_card.update_values(
                    data['official_gold']['buy'], 
                    f"漲跌: {data['official_gold']['buy_change']}"
                )
                
                # Official Platinum
                self.plat_sell_card.update_values(
                    data['official_platinum']['sell'], 
                    f"漲跌: {data['official_platinum']['sell_change']}"
                )
                self.plat_buy_card.update_values(
                    data['official_platinum']['buy'], 
                    f"漲跌: {data['official_platinum']['buy_change']}"
                )
                
                # History
                if 'history' in data and len(data['history']) > 1:
                    history = data['history'][1:] # skip today
                    for i, card in enumerate(self.history_cards):
                        if i < len(history):
                            entry = history[i]
                            # Clean up the date format to be shorter
                            date_parts = entry['date'].split()
                            short_date = date_parts[0] if date_parts else entry['date']
                            card.title_label.configure(text=f"日期: {short_date}")
                            card.update_values(
                                entry['gold_sell'],
                                f"漲跌: {entry['gold_sell_change']}"
                            )

                if hourly_line:
                    threading.Thread(
                        target=_send_hourly_notifications,
                        args=(data,),
                        daemon=True,
                    ).start()

            self.refresh_button.configure(state="normal", text="手動更新")

            # Next auto refresh: top of next hour
            self._schedule_next_hourly_update()

        self.after(0, update_gui)

if __name__ == "__main__":
    _windows_set_appusermodel_id()
    app = GoldApp()
    app.mainloop()
