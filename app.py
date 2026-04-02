
import sys
import os
import threading
import time
from datetime import datetime
import customtkinter as ctk
from tkinter import messagebox

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.my_chatbot import ChatBot


# Design System 
COLORS = {
    'bg_0': '#080C12',   
    'bg_1': '#0E1420',   
    'bg_2': '#141B2B',   
    'bg_3': '#1A2236',   
    'bg_hover': '#1F2A40',

    'accent': '#4F8EF7',
    'accent_dim': '#2A4A8A',
    'accent_glow': '#1A2E55',

    'text_1': '#EEF2FF',   
    'text_2': '#94A3C0',   
    'text_3': '#5A6A88',   

    'user_bg': '#1A3060',
    'user_border': '#2A4A8A',
    'user_text': '#C7DCFF',

    'bot_border': '#1E2A42',
    'border': '#1E2A42',

    'green': '#34D399',   
}


FONTS = {
    'title':    ('Segoe UI', 15, 'bold'),
    'heading':  ('Segoe UI', 12, 'bold'),
    'body':     ('Segoe UI', 12),
    'body_sm':  ('Segoe UI', 11),
    'caption':  ('Segoe UI', 10),
    'mono':     ('Consolas', 10),
    'mono_sm':  ('Consolas', 9),
}


class RoundedFrame(ctk.CTkFrame):
    """CTkFrame with consistent styling shorthand."""
    def __init__(self, parent, bg=None, border=None, **kw):
        super().__init__(
            parent,
            fg_color=bg or COLORS['bg_2'],
            border_color=border or COLORS['border'],
            border_width=1,
            **kw
        )


class MessageBubble(ctk.CTkFrame):
    """A single chat message: avatar + sender label + bubble + timestamp."""

    def __init__(self, parent, text: str, is_user: bool, timestamp: str = '', confidence: float | None = None):
        super().__init__(parent, fg_color='transparent')

        self.grid_columnconfigure(0, weight=1)
        anchor = 'e' if is_user else 'w'
        pad_left = 60 if is_user else 0
        pad_right = 0 if is_user else 60

        # Outer row frame 
        row = ctk.CTkFrame(self, fg_color='transparent')
        row.pack(fill='x', padx=(pad_left, pad_right))

        # Avatar
        av_text = '👤' if is_user else '🤖'
        av_bg = COLORS['accent_dim'] if is_user else COLORS['bg_2']
        avatar = ctk.CTkLabel(
            row, text=av_text,
            width=30, height=30,
            font=ctk.CTkFont(size=14),
            fg_color=av_bg, corner_radius=8,
            text_color=COLORS['text_1']
        )

        # Content column
        col = ctk.CTkFrame(row, fg_color='transparent')

        if is_user:
            col.pack(side='right', fill='x', expand=True, padx=(0, 8))
            avatar.pack(side='right')
        else:
            avatar.pack(side='left')
            col.pack(side='left', fill='x', expand=True, padx=(8, 0))

        # Sender label
        sender = 'You' if is_user else 'FAQ Assistant'
        ctk.CTkLabel(
            col, text=sender,
            font=ctk.CTkFont(family='Segoe UI', size=10, weight='bold'),
            text_color=COLORS['text_3'],
            anchor='e' if is_user else 'w'
        ).pack(fill='x', padx=4, pady=(0, 2))

        # Bubble
        bubble_bg = COLORS['user_bg'] if is_user else COLORS['bg_2']
        bubble_border = COLORS['user_border'] if is_user else COLORS['bot_border']
        bubble_text = COLORS['user_text'] if is_user else COLORS['text_1']

        bubble = ctk.CTkFrame(
            col,
            fg_color=bubble_bg,
            border_color=bubble_border,
            border_width=1,
            corner_radius=14
        )
        bubble.pack(fill='x')

        ctk.CTkLabel(
            bubble, text=text,
            font=ctk.CTkFont(family='Segoe UI', size=12),
            text_color=bubble_text,
            wraplength=420,
            justify='left',
            anchor='w'
        ).pack(padx=14, pady=(10, 8), fill='x')

        # Timestamp
        if timestamp:
            ctk.CTkLabel(
                col, text=timestamp,
                font=ctk.CTkFont(family='Consolas', size=9),
                text_color=COLORS['text_3'],
                anchor='e' if is_user else 'w'
            ).pack(fill='x', padx=4, pady=(2, 0))


class TypingIndicator(ctk.CTkFrame):
    """Animated 3-dot typing indicator."""

    def __init__(self, parent):
        super().__init__(parent, fg_color='transparent')
        self._running = False
        self._job = None

        row = ctk.CTkFrame(self, fg_color='transparent')
        row.pack(anchor='w')

        # Avatar
        ctk.CTkLabel(
            row, text='🤖', width=30, height=30,
            font=ctk.CTkFont(size=14),
            fg_color=COLORS['bg_3'], corner_radius=8
        ).pack(side='left', padx=(0, 8))

        bubble = ctk.CTkFrame(
            row,
            fg_color=COLORS['bg_2'],
            border_color=COLORS['bot_border'],
            border_width=1,
            corner_radius=14
        )
        bubble.pack(side='left')

        dot_row = ctk.CTkFrame(bubble, fg_color='transparent')
        dot_row.pack(padx=16, pady=12)

        self._dots = []
        for _ in range(3):
            d = ctk.CTkLabel(
                dot_row, text='●',
                font=ctk.CTkFont(size=8),
                text_color=COLORS['text_3']
            )
            d.pack(side='left', padx=3)
            self._dots.append(d)

    def start(self):
        self._running = True
        self._step = 0
        self._animate()

    def stop(self):
        self._running = False
        if self._job:
            try:
                self.after_cancel(self._job)
            except Exception:
                pass

    def _animate(self):
        if not self._running:
            return
        for i, dot in enumerate(self._dots):
            active = (i == self._step % 3)
            dot.configure(
                text_color=COLORS['accent'] if active else COLORS['text_3'],
                font=ctk.CTkFont(size=10 if active else 8)
            )
        self._step += 1
        self._job = self.after(350, self._animate)


class SidebarStat(ctk.CTkFrame):
    """A tiny key-value stat row for the sidebar."""

    def __init__(self, parent, label, value, color=None):
        super().__init__(
            parent,
            fg_color=COLORS['bg_2'],
            border_color=COLORS['border'],
            border_width=1,
            corner_radius=8
        )
        ctk.CTkLabel(
            self, text=label,
            font=ctk.CTkFont(family='Segoe UI', size=11),
            text_color=COLORS['text_3']
        ).pack(side='left', padx=10, pady=7)
        self._val = ctk.CTkLabel(
            self, text=value,
            font=ctk.CTkFont(family='Consolas', size=11, weight='bold'),
            text_color=color or COLORS['text_1']
        )
        self._val.pack(side='right', padx=10, pady=7)

    def update_value(self, v):
        self._val.configure(text=v)


# MAIN APP 
class ChatbotApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("FAQ Chatbot — AI Assistant")
        self.geometry("1060x720")
        self.minsize(720, 520)
        self.resizable(True, True)
        self.configure(fg_color=COLORS['bg_1'])

        # State
        self.chatbot = None
        self._msg_count = 0
        self._typing_wid = None

        # Layout grid 
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self._build_sidebar()
        self._build_main()

        self._init_chatbot_async()

    #  SIDEBAR 

    def _build_sidebar(self):
        sb = ctk.CTkFrame(
            self,
            width=230,
            fg_color=COLORS['bg_0'],
            border_color=COLORS['border'],
            border_width=1,
            corner_radius=0
        )
        sb.grid(row=0, column=0, sticky='nsew')
        sb.grid_propagate(False)
        sb.grid_rowconfigure(99, weight=1)   # push status to bottom

        # Brand
        brand = ctk.CTkFrame(sb, fg_color='transparent', height=66)
        brand.pack(fill='x', padx=0)
        brand.pack_propagate(False)

        icon = ctk.CTkLabel(
            brand, text='🤖', width=38, height=38,
            font=ctk.CTkFont(size=18),
            fg_color=COLORS['accent_dim'], corner_radius=10
        )
        icon.pack(side='left', padx=(14, 8), pady=14)

        title_col = ctk.CTkFrame(brand, fg_color='transparent')
        title_col.pack(side='left')
        ctk.CTkLabel(
            title_col, text='FAQ Assistant',
            font=ctk.CTkFont(family='Segoe UI', size=13, weight='bold'),
            text_color=COLORS['text_1']
        ).pack(anchor='w')
        ctk.CTkLabel(
            title_col, text='v2.0 · AI-Powered',
            font=ctk.CTkFont(family='Consolas', size=9),
            text_color=COLORS['text_3']
        ).pack(anchor='w')

        self._sep(sb)

        # Nav items
        self._section_label(sb, 'Navigation')
        
        nav_items = [
            ('💬', 'Chat', True),
        ]
        for icon_t, label, active in nav_items:
            self._nav_item(sb, icon_t, label, active)

        self._sep(sb)

        # Quick topics
        self._section_label(sb, 'Quick Topics')
        chips = ctk.CTkFrame(sb, fg_color='transparent')
        chips.pack(fill='x', padx=12, pady=(0, 8))
        
        QUICK = [
            ('🔑', 'Reset password'),
            ('💳', 'Payment methods'),
            ('📦', 'Track my order'),
            ('↩️', 'Request refund'),
            ('🛠', 'Contact support'),
        ]
        for em, label in QUICK:
            self._quick_chip(chips, em, label)

        # Spacer
        ctk.CTkFrame(sb, fg_color='transparent').pack(fill='both', expand=True)

        # Status strip
        status_bar = ctk.CTkFrame(
            sb, fg_color=COLORS['bg_2'],
            border_color=COLORS['border'], border_width=1,
            height=38, corner_radius=0
        )
        status_bar.pack(fill='x', side='bottom')
        status_bar.pack_propagate(False)

        dot = ctk.CTkLabel(
            status_bar, text='●', width=14,
            font=ctk.CTkFont(size=9),
            text_color=COLORS['text_3']   # will be updated
        )
        dot.pack(side='left', padx=(12, 4))
        self._status_dot = dot

        self._status_lbl = ctk.CTkLabel(
            status_bar,
            text='Initializing…',
            font=ctk.CTkFont(family='Segoe UI', size=11),
            text_color=COLORS['text_3']
        )
        self._status_lbl.pack(side='left')

    def _sep(self, parent):
        ctk.CTkFrame(
            parent, height=1,
            fg_color=COLORS['border'], corner_radius=0
        ).pack(fill='x', pady=6)

    def _section_label(self, parent, text):
        ctk.CTkLabel(
            parent, text=text.upper(),
            font=ctk.CTkFont(family='Consolas', size=9),
            text_color=COLORS['text_3'],
            anchor='w'
        ).pack(fill='x', padx=18, pady=(4, 4))

    def _nav_item(self, parent, icon, label, active):
        bg = COLORS['accent_glow'] if active else 'transparent'
        color = COLORS['accent'] if active else COLORS['text_2']

        row = ctk.CTkFrame(parent, fg_color=bg, corner_radius=8, height=34)
        row.pack(fill='x', padx=10, pady=2)
        row.pack_propagate(False)

        ctk.CTkLabel(
            row, text=icon, width=20,
            font=ctk.CTkFont(size=13),
            text_color=color, fg_color='transparent'
        ).pack(side='left', padx=(10, 6))
        ctk.CTkLabel(
            row, text=label,
            font=ctk.CTkFont(family='Segoe UI', size=12),
            text_color=color, fg_color='transparent'
        ).pack(side='left')

    def _quick_chip(self, parent, emoji, label):
        def on_click():
            self.input_box.delete(0, 'end')
            self.input_box.insert(0, label)
            self._send_message()

        btn = ctk.CTkButton(
            parent, text=f'{emoji}  {label}',
            font=ctk.CTkFont(family='Segoe UI', size=11),
            fg_color=COLORS['bg_3'],
            hover_color=COLORS['accent_glow'],
            text_color=COLORS['text_2'],
            border_color=COLORS['border'],
            border_width=1,
            corner_radius=20,
            height=26,
            anchor='w',
            command=on_click
        )
        btn.pack(fill='x', pady=2)

    # MAIN PANEL 

    def _build_main(self):
        main = ctk.CTkFrame(self, fg_color=COLORS['bg_1'], corner_radius=0)
        main.grid(row=0, column=1, sticky='nsew')
        main.grid_rowconfigure(1, weight=1)
        main.grid_columnconfigure(0, weight=1)

        self._build_chat_header(main)
        self._build_chat_area(main)
        self._build_suggestions(main)
        self._build_input_area(main)

    def _build_chat_header(self, parent):
        hdr = ctk.CTkFrame(
            parent,
            fg_color=COLORS['bg_1'],
            border_color=COLORS['border'],
            border_width=1,
            height=66, corner_radius=0
        )
        hdr.grid(row=0, column=0, sticky='ew')
        hdr.grid_propagate(False)

        # Avatar + info
        av = ctk.CTkLabel(
            hdr, text='🤖', width=38, height=38,
            font=ctk.CTkFont(size=18),
            fg_color=COLORS['accent_dim'], corner_radius=10
        )
        av.pack(side='left', padx=(16, 10), pady=14)

        info = ctk.CTkFrame(hdr, fg_color='transparent')
        info.pack(side='left')
        ctk.CTkLabel(
            info, text='FAQ Assistant',
            font=ctk.CTkFont(family='Segoe UI', size=13, weight='bold'),
            text_color=COLORS['text_1']
        ).pack(anchor='w')
        ctk.CTkLabel(
            info, text='Responds instantly · Powered by local AI',
            font=ctk.CTkFont(family='Segoe UI', size=10),
            text_color=COLORS['text_3']
        ).pack(anchor='w')

        # Clear chat button
        self.clear_btn = ctk.CTkButton(
            hdr, text='🗑', width=32, height=32,
            font=ctk.CTkFont(size=13),
            fg_color=COLORS['bg_3'],
            hover_color=COLORS['bg_hover'],
            text_color=COLORS['text_2'],
            border_color=COLORS['border'],
            border_width=1,
            corner_radius=8,
            command=self._clear_chat
        )
        self.clear_btn.pack(side='right', padx=4, pady=16)

        # Tooltip for clear chat button
        self.clear_btn.bind('<Enter>', lambda e: self.clear_btn.configure(text='Clear Chat'))
        self.clear_btn.bind('<Leave>', lambda e: self.clear_btn.configure(text='🗑'))

    def _clear_chat(self):
        """Clears the chat area."""
        for widget in self.chat_scroll.winfo_children():
            widget.destroy()
        self._msg_count = 0
        self._status_lbl.configure(text='Chat cleared. Start asking!')

    def _build_chat_area(self, parent):
        self.chat_scroll = ctk.CTkScrollableFrame(
            parent,
            fg_color=COLORS['bg_1'],
            scrollbar_button_color=COLORS['bg_3'],
            scrollbar_button_hover_color=COLORS['bg_hover']
        )
        self.chat_scroll.grid(row=1, column=0, sticky='nsew')
        self.chat_scroll.grid_columnconfigure(0, weight=1)

        # Date divider
        div = ctk.CTkFrame(self.chat_scroll, fg_color='transparent', height=28)
        div.pack(fill='x', padx=20, pady=(12, 6))
        ctk.CTkFrame(div, fg_color=COLORS['border'], height=1).pack(
            fill='x', side='left', expand=True, padx=(0, 10), pady=13
        )
        ctk.CTkLabel(
            div,
            text=datetime.now().strftime('Today · %b %d %Y'),
            font=ctk.CTkFont(family='Consolas', size=9),
            text_color=COLORS['text_3']
        ).pack(side='left')
        ctk.CTkFrame(div, fg_color=COLORS['border'], height=1).pack(
            fill='x', side='left', expand=True, padx=(10, 0), pady=13
        )

    def _build_suggestions(self, parent):
        bar = ctk.CTkFrame(
            parent,
            fg_color=COLORS['bg_1'],
            border_color=COLORS['border'],
            border_width=1,
            height=46, corner_radius=0
        )
        bar.grid(row=2, column=0, sticky='ew')
        bar.grid_propagate(False)

        ctk.CTkLabel(
            bar, text='Quick:',
            font=ctk.CTkFont(family='Segoe UI', size=10),
            text_color=COLORS['text_3']
        ).pack(side='left', padx=(14, 6))

        suggestions = [
            ('🔑', 'Reset password'),
            ('💳', 'Payment methods'),
            ('📦', 'Track my order'),
            ('↩️', 'Request refund'),
            ('🛠', 'Contact support'),
        ]

        for em, label in suggestions:
            btn = ctk.CTkButton(
                bar, text=f'{em} {label}',
                font=ctk.CTkFont(family='Segoe UI', size=11),
                fg_color=COLORS['bg_3'],
                hover_color=COLORS['accent_glow'],
                text_color=COLORS['text_2'],
                border_color=COLORS['border'],
                border_width=1,
                corner_radius=20,
                height=28,
                command=lambda l=label: self._send_suggestion(l)
            )
            btn.pack(side='left', padx=4, pady=9)

    def _build_input_area(self, parent):
        area = ctk.CTkFrame(
            parent,
            fg_color=COLORS['bg_1'],
            border_color=COLORS['border'],
            border_width=1,
            height=74, corner_radius=0
        )
        area.grid(row=3, column=0, sticky='ew')
        area.grid_propagate(False)
        area.grid_columnconfigure(0, weight=1)

        # Input row
        row = ctk.CTkFrame(area, fg_color='transparent')
        row.grid(row=0, column=0, columnspan=2, sticky='ew', padx=14, pady=(12, 0))
        row.grid_columnconfigure(0, weight=1)

        self.input_box = ctk.CTkEntry(
            row,
            placeholder_text='Ask a question about accounts, orders, payments…',
            font=ctk.CTkFont(family='Segoe UI', size=12),
            fg_color=COLORS['bg_3'],
            border_color=COLORS['border'],
            text_color=COLORS['text_1'],
            placeholder_text_color=COLORS['text_3'],
            border_width=1,
            corner_radius=12,
            height=40
        )
        self.input_box.grid(row=0, column=0, sticky='ew', padx=(0, 10))
        self.input_box.bind('<Return>', self._send_message)

        self.send_btn = ctk.CTkButton(
            row, text='  ↑  Send',
            font=ctk.CTkFont(family='Segoe UI', size=12, weight='bold'),
            fg_color=COLORS['accent'],
            hover_color='#3B73D4',
            text_color='#FFFFFF',
            corner_radius=12,
            height=40,
            width=100,
            command=self._send_message
        )
        self.send_btn.grid(row=0, column=1)

        # Meta row
        meta = ctk.CTkFrame(area, fg_color='transparent')
        meta.grid(row=1, column=0, columnspan=2, sticky='ew', padx=18, pady=(4, 0))
        ctk.CTkLabel(
            meta, text='↵ Enter to send',
            font=ctk.CTkFont(family='Consolas', size=9),
            text_color=COLORS['text_3']
        ).pack(side='left')

        self._meta_right = ctk.CTkLabel(
            meta, text='0 messages this session',
            font=ctk.CTkFont(family='Consolas', size=9),
            text_color=COLORS['text_3']
        )
        self._meta_right.pack(side='right')

    # CHATBOT LOGIC 

    def _init_chatbot_async(self):
        def load():
            try:
                self.chatbot = ChatBot("data/faqs.json")
                self.after(0, self._on_ready)
            except Exception as e:
                self.after(0, lambda: self._on_error(str(e)))
        threading.Thread(target=load, daemon=True).start()

    def _on_ready(self):
        self._status_dot.configure(text_color=COLORS['green'])
        self._status_lbl.configure(
            text='Online · Model ready',
            text_color=COLORS['green']
        )
        self._add_bot_message(
            "Hello! 👋 I'm your FAQ Assistant — ask me anything about "
            "accounts, passwords, payments, orders, or refunds.",
        )

    def _on_error(self, msg):
        self._status_dot.configure(text_color=COLORS['red'])
        self._status_lbl.configure(text='Error', text_color=COLORS['red'])
        messagebox.showerror("Startup Error", msg)

    def _send_message(self, event=None):
        if not self.chatbot:
            return
        text = self.input_box.get().strip()
        if not text:
            return
        self.input_box.delete(0, 'end')
        self._add_user_message(text)
        self.send_btn.configure(state='disabled')
        self._show_typing()

        def worker():
            time.sleep(0.45)
            response = self.chatbot.get_response(text)
            self.after(0, lambda: self._handle_response(response))

        threading.Thread(target=worker, daemon=True).start()

    def _handle_response(self, response):
        self._hide_typing()
        msg = response.get('message', '…')
        self._add_bot_message(msg)

        self._msg_count += 2
        self._meta_right.configure(
            text=f'{self._msg_count} messages this session'
        )
        self.send_btn.configure(state='normal')
        self.input_box.focus()

    def _send_suggestion(self, text):
        self.input_box.delete(0, 'end')
        self.input_box.insert(0, text)
        self._send_message()

    # Message helpers 

    def _add_user_message(self, text):
        ts = datetime.now().strftime('%I:%M %p')
        bubble = MessageBubble(
            self.chat_scroll, text=text, is_user=True, timestamp=ts
        )
        bubble.pack(fill='x', padx=16, pady=5)
        self._scroll_bottom()

    def _add_bot_message(self, text):
        ts = datetime.now().strftime('%I:%M %p')
        bubble = MessageBubble(
            self.chat_scroll, text=text, is_user=False, timestamp=ts
        )
        bubble.pack(fill='x', padx=16, pady=5)
        self._scroll_bottom()

    def _show_typing(self):
        self._typing_wid = TypingIndicator(self.chat_scroll)
        self._typing_wid.pack(fill='x', padx=16, pady=5)
        self._typing_wid.start()
        self._scroll_bottom()

    def _hide_typing(self):
        if self._typing_wid:
            self._typing_wid.stop()
            self._typing_wid.destroy()
            self._typing_wid = None

    def _scroll_bottom(self):
        self.after(80, lambda: self.chat_scroll._parent_canvas.yview_moveto(1.0))


#  Entry Point 

def run_app():
    app = ChatbotApp()
    app.mainloop()


if __name__ == '__main__':
    run_app()
