import pytesseract
from PIL import Image, ImageFile, ImageOps
import os
import customtkinter as ctk
from tkinter import filedialog, messagebox
import sys
import pyperclip

ImageFile.LOAD_TRUNCATED_IMAGES = True

# Tesseract Paths and Environment Setup
tesseract_exe = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
tessdata_dir = r'C:\Program Files\Tesseract-OCR\tessdata'

if not os.path.exists(tesseract_exe):
    tesseract_exe = r'C:\Users\tamil\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'
    tessdata_dir = r'C:\Users\tamil\AppData\Local\Programs\Tesseract-OCR\tessdata'

pytesseract.pytesseract.tesseract_cmd = tesseract_exe
os.environ['TESSDATA_PREFIX'] = tessdata_dir

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class TamizhVizhiApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("TamizhVizhi - Modern OCR")
        self.geometry("750x750")

        self.label = ctk.CTkLabel(self, text="TamizhVizhi OCR Scanner", font=("Arial", 28, "bold"))
        self.label.pack(pady=20)

        self.button_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.button_frame.pack(pady=10)

        self.btn = ctk.CTkButton(self.button_frame, text="Select Image", command=self.select_and_ocr, 
                                 corner_radius=10, font=("Arial", 14, "bold"), width=160, height=40)
        self.btn.grid(row=0, column=0, padx=15)

        self.copy_btn = ctk.CTkButton(self.button_frame, text="Copy Text", command=self.copy_to_clipboard, 
                                      corner_radius=10, font=("Arial", 14, "bold"), fg_color="#28a745", 
                                      hover_color="#218838", width=160, height=40)
        self.copy_btn.grid(row=0, column=1, padx=15)

        self.output_text = ctk.CTkTextbox(self, width=680, height=500, corner_radius=15, 
                                          border_width=2, border_color="#3b8ed0", font=("Arial", 18))
        self.output_text.pack(pady=20, padx=20)

    def select_and_ocr(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])
        if file_path:
            self.output_text.delete("1.0", ctk.END)
            self.output_text.insert("1.0", "Processing... Please wait.")
            self.update()
            
            try:
                img = Image.open(file_path)
                img = ImageOps.grayscale(img) 
                img = ImageOps.autocontrast(img) 
                
                custom_config = r'--oem 3 --psm 3'
                text = pytesseract.image_to_string(img, lang='tam', config=custom_config)
                
                self.output_text.delete("1.0", ctk.END)
                
                if text.strip():
                    self.output_text.insert("1.0", text)
                    try:
                        with open("output.txt", "w", encoding="utf-8") as f:
                            f.write(text)
                    except:
                        pass
                else:
                    self.output_text.insert("1.0", "No Tamil text detected.")
                
            except Exception as e:
                self.output_text.delete("1.0", ctk.END)
                self.output_text.insert(ctk.END, f"Error: {str(e)}")

    def copy_to_clipboard(self):
        extracted_text = self.output_text.get("1.0", ctk.END).strip()
        if extracted_text and "Processing..." not in extracted_text:
            pyperclip.copy(extracted_text)
            messagebox.showinfo("Success", "Text copied to clipboard!")
        else:
            messagebox.showwarning("Warning", "Nothing to copy!")

if __name__ == "__main__":
    try:
        app = TamizhVizhiApp()
        app.mainloop()
    except Exception as e:
        print(f"Error: {e}")