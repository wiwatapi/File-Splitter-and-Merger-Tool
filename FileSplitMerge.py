import os
import shutil
import math
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

class FileSplitterMerger:
    def __init__(self, root):
        # ตั้งค่าหน้าต่างหลัก
        self.root = root
        self.root.title("โปรแกรมแบ่งและรวมไฟล์")
        self.root.geometry("800x600")
        self.root.configure(bg="#f0f0f0")
        
        # กำหนดตัวแปรสำหรับเก็บค่าพาธ
        self.source_path = tk.StringVar()
        self.destination_path = tk.StringVar()
        self.max_files_per_folder = tk.IntVar(value=500)
        
        # ตัวแปรสำหรับแถบความคืบหน้า
        self.progress_var = tk.DoubleVar()
        self.progress_frame = None
        self.progress_bar = None
        self.progress_label = None
        
        # กำหนดสไตล์ต่างๆ
        self.setup_styles()
        
        # ปรับแต่งสไตล์ของแท็บ
        self.setup_notebook_style()
        
        # สร้าง Notebook (แท็บ) ที่มีขนาดใหญ่ขึ้น
        self.notebook = ttk.Notebook(root, style="Custom.TNotebook", padding=[5, 5])
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # สร้างแท็บแบ่งไฟล์ (ใช้ tk.Frame แทน ttk.Frame)
        self.split_tab = tk.Frame(self.notebook, bg='#D6FFD6')
        self.notebook.add(self.split_tab, text="แบ่งไฟล์")
        
        # สร้างแท็บรวมไฟล์ (ใช้ tk.Frame แทน ttk.Frame)
        self.merge_tab = tk.Frame(self.notebook, bg='#FFD6E5')
        self.notebook.add(self.merge_tab, text="รวมไฟล์")
        
        # สร้าง UI
        self.create_split_tab()
        self.create_merge_tab()
    
    def setup_styles(self):
        """กำหนดสไตล์สำหรับ UI"""
        # กำหนดสไตล์ของปุ่มทั่วไป
        button_style = ttk.Style()
        button_style.configure('TButton', font=('Tahoma', 14))
        
        # กำหนดสไตล์ของ Label
        label_style = ttk.Style()
        label_style.configure('TLabel', font=('Tahoma', 14))
        
        # กำหนดสไตล์ของ Entry
        entry_style = ttk.Style()
        entry_style.configure('TEntry', font=('Tahoma', 14))
        
        # สร้างสไตล์สำหรับปุ่มแบ่งไฟล์
        button_style.configure('Split.TButton', font=('Tahoma', 18, 'bold'))
        
        # สร้างสไตล์สำหรับปุ่มรวมไฟล์
        button_style.configure('Merge.TButton', font=('Tahoma', 18, 'bold'), foreground='blue')
        
        # สร้างสไตล์สำหรับเฟรม
        frame_style = ttk.Style()
        frame_style.configure('Split.TFrame', background='#D6FFD6')  # สีเขียวอ่อน
        frame_style.configure('Merge.TFrame', background='#FFD6E5')  # สีชมพูอ่อน
        
        # ตั้งค่าสีพื้นหลังของ LabelFrame
        frame_style.configure('Split.TLabelframe', background='#D6FFD6')  # สีเขียวอ่อน
        frame_style.configure('Split.TLabelframe.Label', background='#D6FFD6')  # สีเขียวอ่อน
        frame_style.configure('Merge.TLabelframe', background='#FFD6E5')  # สีชมพูอ่อน
        frame_style.configure('Merge.TLabelframe.Label', background='#FFD6E5')  # สีชมพูอ่อน
        
        # กำหนดค่าสีพื้นหลังของ Label ให้เข้ากับพื้นหลัง
        label_style.configure('Split.TLabel', background='#D6FFD6')
        label_style.configure('Merge.TLabel', background='#FFD6E5')
    
    def setup_notebook_style(self):
        """กำหนดสไตล์สำหรับ Notebook (แท็บ)"""
        notebook_style = ttk.Style()
        
        # กำหนดสไตล์หลักของ Notebook และแท็บ
        notebook_style.configure("Custom.TNotebook", font=('Tahoma', 20, 'bold'))
        notebook_style.configure("Custom.TNotebook.Tab", font=('Tahoma', 20, 'bold'), padding=[25, 12])
        
        # เปลี่ยนสีเมื่อเลือกแท็บ
        notebook_style.map("Custom.TNotebook.Tab",
            background=[("selected", "#D6FFD6"), ("active", "#FFD6E5")],
            foreground=[("selected", "#000000"), ("active", "#000000")]
        )
    
    def create_split_tab(self):
        """สร้าง UI สำหรับแท็บแบ่งไฟล์"""
        # กรอบสำหรับเลือกโฟลเดอร์ต้นทาง
        source_frame = tk.LabelFrame(self.split_tab, text="โฟลเดอร์ต้นทาง", padx=10, pady=5, bg='#D6FFD6', font=('Tahoma', 14))
        source_frame.pack(fill="x", padx=10, pady=10)
        
        source_label = tk.Label(source_frame, text="เลือกโฟลเดอร์ที่มีไฟล์ที่ต้องการแบ่ง:", font=('Tahoma', 14), bg='#D6FFD6')
        source_label.pack(anchor="w", pady=5)
        
        path_frame = tk.Frame(source_frame, bg='#D6FFD6')
        path_frame.pack(fill="x", pady=5)
        
        ttk.Entry(path_frame, textvariable=self.source_path, width=60, font=('Tahoma', 14)).pack(side="left", padx=5)
        ttk.Button(path_frame, text="เลือกโฟลเดอร์", command=self.browse_source_directory, style='TButton').pack(side="left", padx=5)
        
        # กรอบสำหรับเลือกโฟลเดอร์ปลายทาง
        dest_frame = tk.LabelFrame(self.split_tab, text="โฟลเดอร์ปลายทาง", padx=10, pady=5, bg='#D6FFD6', font=('Tahoma', 14))
        dest_frame.pack(fill="x", padx=10, pady=10)
        
        dest_label = tk.Label(dest_frame, text="เลือกตำแหน่งที่ต้องการสร้างโฟลเดอร์ย่อย:", font=('Tahoma', 14), bg='#D6FFD6')
        dest_label.pack(anchor="w", pady=5)
        
        dest_path_frame = tk.Frame(dest_frame, bg='#D6FFD6')
        dest_path_frame.pack(fill="x", pady=5)
        
        ttk.Entry(dest_path_frame, textvariable=self.destination_path, width=60, font=('Tahoma', 14)).pack(side="left", padx=5)
        ttk.Button(dest_path_frame, text="เลือกโฟลเดอร์", command=self.browse_destination_directory, style='TButton').pack(side="left", padx=5)
        
        # กรอบสำหรับตั้งค่าจำนวนไฟล์ต่อโฟลเดอร์
        config_frame = tk.LabelFrame(self.split_tab, text="ตั้งค่าการแบ่ง", padx=10, pady=5, bg='#D6FFD6', font=('Tahoma', 14))
        config_frame.pack(fill="x", padx=10, pady=10)
        
        config_label = tk.Label(config_frame, text="จำนวนไฟล์สูงสุดต่อโฟลเดอร์:", font=('Tahoma', 14), bg='#D6FFD6')
        config_label.pack(anchor="w", pady=5)
        ttk.Entry(config_frame, textvariable=self.max_files_per_folder, width=10, font=('Tahoma', 14)).pack(anchor="w", padx=5, pady=5)
        
        # ปุ่มดำเนินการ
        action_frame = tk.Frame(self.split_tab, bg='#D6FFD6')
        action_frame.pack(fill="x", padx=10, pady=20)
        
        # สร้างปุ่มแบ่งไฟล์ - ใช้ tk.Button แทน ttk.Button เพื่อให้แน่ใจว่าข้อความแสดงถูกต้อง
        split_button = tk.Button(action_frame, text="แบ่งไฟล์", command=self.split_files, 
                               font=('Tahoma', 18, 'bold'), padx=20, pady=10, bg='white')
        split_button.pack(pady=10)
    
    def create_merge_tab(self):
        """สร้าง UI สำหรับแท็บรวมไฟล์"""
        # ล้างเนื้อหาทั้งหมดในแท็บรวมไฟล์ก่อน (ป้องกันการซ้ำซ้อน)
        for widget in self.merge_tab.winfo_children():
            widget.destroy()
            
        # กรอบสำหรับเลือกโฟลเดอร์ต้นทาง
        source_frame = tk.LabelFrame(self.merge_tab, text="โฟลเดอร์ต้นทาง", padx=10, pady=5, bg='#FFD6E5', font=('Tahoma', 14))
        source_frame.pack(fill="x", padx=10, pady=10)
        
        source_label = tk.Label(source_frame, text="เลือกโฟลเดอร์ที่มีโฟลเดอร์ย่อยที่มีไฟล์ที่ต้องการรวม:", font=('Tahoma', 14), bg='#FFD6E5')
        source_label.pack(anchor="w", pady=5)
        
        path_frame = tk.Frame(source_frame, bg='#FFD6E5')
        path_frame.pack(fill="x", pady=5)
        
        ttk.Entry(path_frame, textvariable=self.source_path, width=60, font=('Tahoma', 14)).pack(side="left", padx=5)
        ttk.Button(path_frame, text="เลือกโฟลเดอร์", command=self.browse_source_directory, style='TButton').pack(side="left", padx=5)
        
        # กรอบสำหรับเลือกโฟลเดอร์ปลายทาง
        dest_frame = tk.LabelFrame(self.merge_tab, text="โฟลเดอร์ปลายทาง", padx=10, pady=5, bg='#FFD6E5', font=('Tahoma', 14))
        dest_frame.pack(fill="x", padx=10, pady=10)
        
        dest_label = tk.Label(dest_frame, text="เลือกโฟลเดอร์ที่ต้องการรวมไฟล์:", font=('Tahoma', 14), bg='#FFD6E5')
        dest_label.pack(anchor="w", pady=5)
        
        dest_path_frame = tk.Frame(dest_frame, bg='#FFD6E5')
        dest_path_frame.pack(fill="x", pady=5)
        
        ttk.Entry(dest_path_frame, textvariable=self.destination_path, width=60, font=('Tahoma', 14)).pack(side="left", padx=5)
        ttk.Button(dest_path_frame, text="เลือกโฟลเดอร์", command=self.browse_destination_directory, style='TButton').pack(side="left", padx=5)
        
        # ปุ่มดำเนินการ - มีเพียงปุ่มเดียว
        action_frame = tk.Frame(self.merge_tab, bg='#FFD6E5')
        action_frame.pack(fill="x", padx=10, pady=20)
        
        # สร้างเพียงปุ่มเดียว - ใช้ tk.Button แทน ttk.Button เพื่อให้แน่ใจว่าข้อความแสดงถูกต้อง
        merge_button = tk.Button(action_frame, text="รวมไฟล์", command=self.merge_files, 
                               font=('Tahoma', 18, 'bold'), padx=20, pady=10, bg='white', fg='blue')
        merge_button.pack(pady=10)
    
    def browse_source_directory(self):
        """เปิดหน้าต่างเลือกโฟลเดอร์ต้นทาง"""
        directory = filedialog.askdirectory()
        if directory:
            self.source_path.set(directory)
    
    def browse_destination_directory(self):
        """เปิดหน้าต่างเลือกโฟลเดอร์ปลายทาง"""
        directory = filedialog.askdirectory()
        if directory:
            self.destination_path.set(directory)
    
    def setup_progress_bar(self):
        """สร้างแถบความคืบหน้า"""
        # ลบแถบเก่าถ้ามี
        self.hide_progress_bar()
        
        # สร้างกรอบสำหรับแถบความคืบหน้า
        self.progress_frame = tk.Frame(self.root, bg='#f0f0f0')
        self.progress_frame.pack(fill="x", padx=10, pady=10)
        
        # สร้างป้ายกำกับสำหรับแถบความคืบหน้า
        self.progress_label = tk.Label(self.progress_frame, text="กำลังเตรียมการ...", font=('Tahoma', 14), bg='#f0f0f0')
        self.progress_label.pack(anchor="w", pady=5)
        
        # สร้างแถบความคืบหน้า
        self.progress_bar = ttk.Progressbar(self.progress_frame, orient="horizontal", length=780, mode="determinate", variable=self.progress_var)
        self.progress_bar.pack(fill="x", pady=5)
        
        # รีเซ็ตค่าความคืบหน้า
        self.progress_var.set(0)
    
    def hide_progress_bar(self):
        """ซ่อนแถบความคืบหน้า"""
        if self.progress_frame:
            self.progress_frame.pack_forget()
            self.progress_frame = None
            self.progress_bar = None
            self.progress_label = None
    
    def split_files(self):
        """ตัดไฟล์จากโฟลเดอร์เดียวไปยังหลายโฟลเดอร์ตามจำนวนไฟล์ต่อโฟลเดอร์ที่กำหนด"""
        source_dir = self.source_path.get()
        dest_dir = self.destination_path.get()
        max_files_per_folder = self.max_files_per_folder.get()
        
        if not source_dir or not dest_dir:
            messagebox.showerror("ข้อผิดพลาด", "กรุณาเลือกโฟลเดอร์ต้นทางและปลายทาง")
            return
        
        if max_files_per_folder <= 0:
            messagebox.showerror("ข้อผิดพลาด", "จำนวนไฟล์ต่อโฟลเดอร์ต้องมากกว่า 0")
            return
        
        try:
            # รวบรวมรายการไฟล์ทั้งหมด
            all_files = []
            for root, _, files in os.walk(source_dir):
                for file in files:
                    all_files.append(os.path.join(root, file))
            
            total_files = len(all_files)
            
            if total_files == 0:
                messagebox.showinfo("แจ้งเตือน", "ไม่พบไฟล์ในโฟลเดอร์ต้นทาง")
                return
            
            # เตรียมแถบความคืบหน้า
            self.setup_progress_bar()
            self.progress_label.config(text=f"เตรียมแบ่งไฟล์ {total_files} ไฟล์...")
            self.root.update()
            
            # คำนวณจำนวนโฟลเดอร์ที่ต้องสร้าง
            num_folders = math.ceil(total_files / max_files_per_folder)
            
            # สร้างโฟลเดอร์และคัดลอกไฟล์
            folder_count = 0
            files_processed = 0
            
            while files_processed < total_files:
                # สร้างชื่อโฟลเดอร์ย่อย
                folder_count += 1
                folder_name = f"folder_{folder_count}"
                folder_path = os.path.join(dest_dir, folder_name)
                
                # สร้างโฟลเดอร์หากยังไม่มี
                if not os.path.exists(folder_path):
                    os.makedirs(folder_path)
                
                # คัดลอกไฟล์ไปยังโฟลเดอร์ย่อย (ไม่เกินจำนวนที่กำหนด)
                files_in_this_folder = 0
                
                while files_in_this_folder < max_files_per_folder and files_processed < total_files:
                    source_file = all_files[files_processed]
                    dest_file = os.path.join(folder_path, os.path.basename(source_file))
                    shutil.move(source_file, dest_file)
                    
                    # อัพเดทแถบความคืบหน้า
                    files_processed += 1
                    files_in_this_folder += 1
                    progress = (files_processed / total_files) * 100
                    self.progress_var.set(progress)
                    self.progress_label.config(text=f"กำลังดำเนินการ: {files_processed}/{total_files} ไฟล์ ({progress:.1f}%)")
                    self.root.update()
            
            # ซ่อนแถบความคืบหน้า
            self.hide_progress_bar()
            
            messagebox.showinfo("สำเร็จ", f"ย้ายไฟล์ {total_files} ไฟล์ ลงใน {folder_count} โฟลเดอร์เรียบร้อยแล้ว\nแต่ละโฟลเดอร์มีไฟล์ไม่เกิน {max_files_per_folder} ไฟล์")
        
        except Exception as e:
            self.hide_progress_bar()
            messagebox.showerror("ข้อผิดพลาด", f"เกิดข้อผิดพลาด: {str(e)}")
    
    def merge_files(self):
        """ตัด (cut) ไฟล์จากหลายโฟลเดอร์มาไว้ในโฟลเดอร์เดียว"""
        source_dir = self.source_path.get()
        dest_dir = self.destination_path.get()
        
        if not source_dir or not dest_dir:
            messagebox.showerror("ข้อผิดพลาด", "กรุณาเลือกโฟลเดอร์ต้นทางและปลายทาง")
            return
        
        try:
            # ตรวจสอบว่าโฟลเดอร์ปลายทางมีอยู่หรือไม่
            if not os.path.exists(dest_dir):
                os.makedirs(dest_dir)
            
            # นับจำนวนไฟล์ที่จะย้าย
            total_files = 0
            file_list = []
            
            # รวบรวมไฟล์จากโฟลเดอร์ย่อยทั้งหมด
            for root, _, files in os.walk(source_dir):
                # ข้ามโฟลเดอร์ปลายทางถ้าเป็นโฟลเดอร์ย่อยของต้นทาง
                if os.path.normpath(dest_dir).startswith(os.path.normpath(root)):
                    continue
                # ข้ามโฟลเดอร์ต้นทางถ้าตรงกับต้นทาง
                if os.path.normpath(root) == os.path.normpath(source_dir):
                    continue
                
                for file in files:
                    file_list.append(os.path.join(root, file))
                    total_files += 1
            
            if total_files == 0:
                messagebox.showinfo("แจ้งเตือน", "ไม่พบไฟล์ในโฟลเดอร์ย่อย")
                return
            
            # เตรียมแถบความคืบหน้า
            self.setup_progress_bar()
            self.progress_label.config(text=f"เตรียมย้ายไฟล์ {total_files} ไฟล์...")
            self.root.update()
            
            # ย้ายไฟล์
            files_moved = 0
            
            for source_file in file_list:
                # ตรวจสอบว่าไฟล์ซ้ำหรือไม่
                file_name = os.path.basename(source_file)
                dest_file = os.path.join(dest_dir, file_name)
                count = 1
                original_name, ext = os.path.splitext(file_name)
                
                while os.path.exists(dest_file):
                    # ถ้าไฟล์มีอยู่แล้ว ให้เพิ่มตัวเลขต่อท้าย
                    new_name = f"{original_name}_{count}{ext}"
                    dest_file = os.path.join(dest_dir, new_name)
                    count += 1
                
                # ย้ายไฟล์แทนการคัดลอก
                shutil.move(source_file, dest_file)
                files_moved += 1
                
                # อัพเดทแถบความคืบหน้า
                progress = (files_moved / total_files) * 100
                self.progress_var.set(progress)
                self.progress_label.config(text=f"กำลังดำเนินการ: {files_moved}/{total_files} ไฟล์ ({progress:.1f}%)")
                self.root.update()
            
            # ลบโฟลเดอร์ว่าง
            self.remove_empty_folders(source_dir)
            
            # ซ่อนแถบความคืบหน้า
            self.hide_progress_bar()
            
            messagebox.showinfo("สำเร็จ", f"ย้ายไฟล์ {files_moved} ไฟล์เข้าโฟลเดอร์เรียบร้อยแล้ว")
        
        except Exception as e:
            self.hide_progress_bar()
            messagebox.showerror("ข้อผิดพลาด", f"เกิดข้อผิดพลาด: {str(e)}")
    
    def remove_empty_folders(self, path):
        """ลบโฟลเดอร์ว่างหลังจากย้ายไฟล์"""
        for root, dirs, files in os.walk(path, topdown=False):
            for dir in dirs:
                dir_path = os.path.join(root, dir)
                try:
                    if not os.listdir(dir_path):  # ตรวจสอบว่าโฟลเดอร์ว่างหรือไม่
                        os.rmdir(dir_path)        # ลบโฟลเดอร์ว่าง
                except Exception:
                    pass


def main():
    root = tk.Tk()
    root.option_add("*Font", "Tahoma 14")  # กำหนดฟอนต์เริ่มต้นสำหรับทุก Widget
    app = FileSplitterMerger(root)
    root.mainloop()


if __name__ == "__main__":
    main()