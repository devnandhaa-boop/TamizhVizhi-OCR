import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image
import pytesseract
import os
from pdf2image import convert_from_path
from docx import Document

# --- CONFIGURATION (Portable Paths) ---
current_dir = os.path.dirname(os.path.abspath(__file__))

# Tesseract மற்றும் Poppler பாத்
tesseract_in_folder = os.path.join(current_dir, 'tesseract', 'tesseract.exe')
tesseract_in_root = os.path.join(current_dir, 'tesseract.exe')

if os.path.exists(tesseract_in_folder):
    pytesseract.pytesseract.tesseract_cmd = tesseract_in_folder
else:
    pytesseract.pytesseract.tesseract_cmd = tesseract_in_root

POPPLER_PATH = os.path.join(current_dir, 'poppler', 'Library', 'bin')

class TamizhVizhiOCR(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("TamizhVizhi OCR v2.5")
        self.geometry("1100x800")
        ctk.set_appearance_mode("dark")

        # --- ICON ADDED HERE ---
        self.icon_path = os.path.join(current_dir, "logo.ico")
        if os.path.exists(self.icon_path):
            self.iconbitmap(self.icon_path)

        self.file_path = ""
        self.extracted_text = ""
        self.setup_ui()

    def setup_ui(self):
        self.label_title = ctk.CTkLabel(self, text="TamizhVizhi OCR & Translator", font=("Arial", 28, "bold"))
        self.label_title.pack(pady=20)

        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Left: Preview
        self.preview_frame = ctk.CTkFrame(self.main_frame, width=450)
        self.preview_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        self.preview_label = ctk.CTkLabel(self.preview_frame, text="Select Image or PDF")
        self.preview_label.pack(expand=True)

        # Right: Output
        self.output_frame = ctk.CTkFrame(self.main_frame)
        self.output_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        
        self.lang_option = ctk.CTkOptionMenu(self.output_frame, values=["Tamil", "English", "Tamil + English"])
        self.lang_option.pack(pady=10)

        self.text_area = ctk.CTkTextbox(self.output_frame, font=("Arial", 16))
        self.text_area.pack(fill="both", expand=True, padx=5, pady=5)

        # Buttons
        self.btn_frame = ctk.CTkFrame(self)
        self.btn_frame.pack(fill="x", padx=20, pady=20)

        self.btn_upload = ctk.CTkButton(self.btn_frame, text="Upload File", command=self.upload_file, fg_color="#2c3e50")
        self.btn_upload.pack(side="left", padx=10)

        self.btn_ocr = ctk.CTkButton(self.btn_frame, text="Start OCR", command=self.process_ocr, fg_color="#27ae60")
        self.btn_ocr.pack(side="left", padx=10)

        self.btn_word = ctk.CTkButton(self.btn_frame, text="Save as Word", command=self.save_as_word, state="disabled", fg_color="#2980b9")
        self.btn_word.pack(side="left", padx=10)

        self.btn_copy = ctk.CTkButton(self.btn_frame, text="Copy Text", command=self.copy_text)
        self.btn_copy.pack(side="left", padx=10)

    def upload_file(self):
        self.file_path = filedialog.askopenfilename(filetypes=[("All Supported", "*.png *.jpg *.jpeg *.pdf"), ("PDF Files", "*.pdf"), ("Images", "*.png *.jpg *.jpeg")])
        if self.file_path:
            if self.file_path.lower().endswith('.pdf'):
                self.preview_label.configure(image=None, text=f"PDF Selected:\n{os.path.basename(self.file_path)}")
            else:
                img = Image.open(self.file_path)
                ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(400, 500))
                self.preview_label.configure(image=ctk_img, text="")
            self.text_area.delete("1.0", tk.END)

    def process_ocr(self):
        if not self.file_path:
            messagebox.showwarning("Warning", "Please select a file first!")
            return

        sel_lang = self.lang_option.get()
        lang_code = 'tam' if sel_lang == "Tamil" else 'eng' if sel_lang == "English" else 'tam+eng'

        self.text_area.delete("1.0", tk.END)
        self.text_area.insert("1.0", f"Processing {sel_lang}... Please wait...")
        self.update()

        try:
            if self.file_path.lower().endswith('.pdf'):
                images = convert_from_path(self.file_path, poppler_path=POPPLER_PATH)
                full_text = []
                for i, image in enumerate(images):
                    text = pytesseract.image_to_string(image, lang=lang_code)
                    full_text.append(f"--- Page {i+1} ---\n{text}")
                self.extracted_text = "\n\n".join(full_text)
            else:
                self.extracted_text = pytesseract.image_to_string(Image.open(self.file_path), lang=lang_code)

            self.text_area.delete("1.0", tk.END)
            self.text_area.insert("1.0", self.extracted_text)
            self.btn_word.configure(state="normal")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def save_as_word(self):
        save_path = filedialog.asksaveasfilename(defaultextension=".docx")
        if save_path:
            doc = Document()
            doc.add_paragraph(self.extracted_text)
            doc.save(save_path)
            messagebox.showinfo("Success", "Saved!")

    def copy_text(self):
        self.clipboard_clear()
        self.clipboard_append(self.text_area.get("1.0", tk.END))
        messagebox.showinfo("Success", "Copied!")

if __name__ == "__main__":
    app = TamizhVizhiOCR()
    app.mainloop()