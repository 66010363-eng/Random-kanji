import random
import tkinter as tk
from tkinter import messagebox
import time
import os

class KanjiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Kanji Flashcard")
        
        # ตั้งค่าขนาดหน้าจอ
        self.screen_width = root.winfo_screenwidth()
        self.screen_height = root.winfo_screenheight()
        self.root.geometry(f"{self.screen_width}x{self.screen_height}")

        # ส่วนกลางสำหรับเก็บหน้า (Frames)
        self.container = tk.Frame(self.root)
        self.container.pack(fill="both", expand=True)

        self.show_menu()

    def show_menu(self):
        """หน้าจอสำหรับเลือกไฟล์ N4(1).txt - N4(10).txt"""
        self.clear_frame()
        
        menu_frame = tk.Frame(self.container)
        menu_frame.pack(expand=True)

        tk.Label(menu_frame, text="เลือกไฟล์ที่ต้องการฝึก", font=("Arial", 18, "bold")).pack(pady=20)

        # สร้างปุ่มสำหรับ N4(1) ถึง N4(10)
        grid_frame = tk.Frame(menu_frame)
        grid_frame.pack()

        for i in range(1, 11):
            filename = f"N4({i}).txt"
            btn = tk.Button(
                grid_frame, 
                text=f"ชุดที่ {i}\n({filename})", 
                width=15, height=3,
                bg="#3498db", fg="white",
                font=("Arial", 7, "bold"),
                command=lambda fn=filename: self.start_practice(fn)
            )
            row = (i-1) // 2
            col = (i-1) % 2
            btn.grid(row=row, column=col, padx=10, pady=10)

        # --- เพิ่มปุ่มออกจากโปรแกรมในหน้าเมนู ---
        exit_btn = tk.Button(
            menu_frame, text="ปิดโปรแกรม", bg="#95a5a6", fg="white",
            font=("Arial", 10), command=self.root.destroy
        )
        exit_btn.pack(pady=30)

    def start_practice(self, filename):
        self.filename = filename
        self.all_kanji = self.load_kanji(filename)
        if not self.all_kanji: return

        random.shuffle(self.all_kanji)
        self.setup_practice_ui()
        self.init_variables()
        self.next_kanji()

    def load_kanji(self, filename):
        kanji_data = []
        try:
            with open(filename, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        if "(" in line and ")" in line:
                            parts = line.split("(")
                            kanji = parts[0].strip()
                            reading = parts[1].replace(")", "").strip()
                            kanji_data.append({"kanji": kanji, "reading": reading})
                        else:
                            kanji_data.append({"kanji": line, "reading": "ไม่มีคำอ่าน"})
            return kanji_data
        except FileNotFoundError:
            messagebox.showerror("Error", f"ไม่พบไฟล์ {filename}")
            return []

    def init_variables(self):
        self.current_list = self.all_kanji.copy()
        self.review_list = []
        self.index = 0
        self.round = 1
        self.total_remembered = 0
        self.total_forget = 0
        self.is_showing_answer = False 
        self.start_time = None
        self.time_records = []

    def setup_practice_ui(self):
        self.clear_frame()
        
        usable_h = int(self.screen_height * 0.9)
        self.kanji_font_size = min(int(usable_h * 0.25), 65)
        self.reading_font_size = min(int(usable_h * 0.10), 28)
        self.btn_font_size = min(int(usable_h * 0.06), 25)
        self.info_font_size = 12 # กำหนดเป็น 12 ตามที่คุณต้องการ

        main = tk.Frame(self.container)
        main.pack(fill="both", expand=True)

        # ส่วนหัว (ปุ่มควบคุม)
        header = tk.Frame(main)
        header.pack(fill="x", padx=10, pady=10)

        tk.Button(header, text="⬅ กลับหน้าเมนู", command=self.show_menu).pack(side="left")
        # --- เพิ่มปุ่มออกจากโปรแกรมในหน้าฝึก ---
        tk.Button(header, text="✖ ออก", bg="#f39c12", fg="white", command=self.root.destroy).pack(side="right")

        self.label_kanji = tk.Label(main, text="", font=("Arial", self.kanji_font_size))
        self.label_kanji.pack(expand=True, pady=(20, 0))

        self.label_reading = tk.Label(
            main, text="", font=("Arial", self.reading_font_size), 
            fg="#e67e22", wraplength=self.screen_width - 100, justify="center"
        )
        self.label_reading.pack(expand=True, padx=20) 

        self.progress = tk.Label(main, text="", font=("Arial", self.info_font_size))
        self.progress.pack(pady=5)

        btn_frame = tk.Frame(main)
        btn_frame.pack(fill="x", pady=10)

        self.btn_remember = tk.Button(
            btn_frame, text="✅ จำได้", bg="#2ecc71", fg="white",
            font=("Arial", self.btn_font_size, "bold"), height=2, command=self.handle_remember
        )
        self.btn_remember.pack(fill="x", padx=20, pady=8)

        self.btn_forget = tk.Button(
            btn_frame, text="❌ จำไม่ได้", bg="#e74c3c", fg="white",
            font=("Arial", self.btn_font_size, "bold"), height=2, command=self.handle_forget
        )
        self.btn_forget.pack(fill="x", padx=20, pady=8)

    def next_kanji(self):
        if self.index >= len(self.current_list):
            self.next_round()
            return

        self.is_showing_answer = False
        self.label_kanji.config(text=self.current_list[self.index]["kanji"])
        self.label_reading.config(text="") 
        self.btn_remember.config(text="✅ จำได้")
        self.btn_forget.config(text="❌ จำไม่ได้")

        self.progress.config(
            text=f"ไฟล์: {self.filename} | รอบ {self.round} : {self.index + 1} / {len(self.current_list)}"
        )
        self.start_time = time.time()

    def show_answer(self):
        self.label_reading.config(text=self.current_list[self.index]["reading"])
        self.is_showing_answer = True
        self.btn_remember.config(text="ยืนยันว่าจำได้")
        self.btn_forget.config(text="ยืนยันว่าจำไม่ได้")

    def handle_remember(self):
        if not self.is_showing_answer:
            self.show_answer()
        else:
            self.record_time()
            self.total_remembered += 1
            self.index += 1
            self.next_kanji()

    def handle_forget(self):
        if not self.is_showing_answer:
            self.show_answer()
            self.review_list.append(self.current_list[self.index])
            self.total_forget += 1
        else:
            self.record_time()
            self.index += 1
            self.next_kanji()

    def record_time(self):
        if self.start_time is not None:
            elapsed = time.time() - self.start_time
            self.time_records.append(elapsed)

    def next_round(self):
        if not self.review_list:
            self.show_result()
            return
        messagebox.showinfo("ทบทวน", f"เข้าสู่รอบทบทวนที่ {self.round + 1}")
        self.round += 1
        self.current_list = self.review_list.copy()
        random.shuffle(self.current_list)
        self.review_list.clear()
        self.index = 0
        self.next_kanji()

    def show_result(self):
        avg_time = sum(self.time_records) / len(self.time_records) if self.time_records else 0
        messagebox.showinfo("สรุปผล", f"เก่งมาก! ไฟล์ {self.filename} จบแล้ว\nเฉลี่ย {avg_time:.2f} วินาที/ข้อ")
        self.show_menu()

    def clear_frame(self):
        for widget in self.container.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = KanjiApp(root)
    root.mainloop()
