import streamlit as st
from PIL import Image, ImageOps
import pytesseract
import io
import re
import zipfile

# --- CONFIGURATION ---
# If you are on Windows, uncomment the line below and ensure the path is correct:
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

st.set_page_config(page_title="Batch Image AI Fixer", layout="wide")

def get_auto_rotation(image):
    """Combines EXIF and OCR to find the correct orientation."""
    image = ImageOps.exif_transpose(image)
    try:
        osd = pytesseract.image_to_osd(image)
        angle = int(re.search(r'(?<=Rotate: )\d+', osd).group(0))
        if angle != 0:
            image = image.rotate(-angle, expand=True)
    except:
        pass
    return image

st.title("📦 Batch AI Image Fixer")
st.write("Upload multiple images. We'll fix their rotation, compress them, and give you a ZIP file.")

# --- SIDEBAR SETTINGS ---
st.sidebar.header("Global Settings")
quality = st.sidebar.slider("Compression Quality", 1, 100, 70)
st.sidebar.info("Higher quality = larger files. 70 is recommended.")

# --- 1. MULTIPLE FILE UPLOAD ---
uploaded_files = st.file_uploader(
    "Upload Images", 
    type=["jpg", "jpeg", "png", "webp"], 
    accept_multiple_files=True
)

if uploaded_files:
    st.write(f"📂 Total images selected: **{len(uploaded_files)}**")
    
    # We use a BytesIO object to store our ZIP file in memory
    zip_buffer = io.BytesIO()
    
    if st.button("🚀 Process All Images"):
        progress_bar = st.progress(0)
        processed_count = 0
        
        with zipfile.ZipFile(zip_buffer, "w") as zip_file:
            # Create a preview area for the user
            preview_cols = st.columns(4)
            
            for i, file in enumerate(uploaded_files):
                # Load and Process
                img = Image.open(file)
                fixed_img = get_auto_rotation(img)
                
                # Convert to RGB for JPEG standard
                if fixed_img.mode in ("RGBA", "P"):
                    fixed_img = fixed_img.convert("RGB")
                
                # Save processed image to a temporary buffer
                img_tmp_buf = io.BytesIO()
                fixed_img.save(img_tmp_buf, format="JPEG", optimize=True, quality=quality)
                
                # Add to ZIP
                zip_file.writestr(f"fixed_{file.name.split('.')[0]}.jpg", img_tmp_buf.getvalue())
                
                # Show a small preview of the first few images
                if i < 4:
                    with preview_cols[i]:
                        st.image(img_tmp_buf.getvalue(), caption=f"Fixed: {file.name}")
                
                # Update progress
                processed_count += 1
                progress_bar.progress(processed_count / len(uploaded_files))

        st.success(f"✅ Successfully processed {len(uploaded_files)} images!")

        # --- 5. DOWNLOAD THE ZIP ---
        st.download_button(
            label="⬇️ Download All as ZIP",
            data=zip_buffer.getvalue(),
            file_name="processed_images.zip",
            mime="application/zip"
        )
else:
    st.info("Upload one or more images to begin batch processing.")