import streamlit as st
from PIL import Image, ImageOps
import numpy as np
import io

st.set_page_config(page_title="Procesador de Gris", layout="centered")

st.title("Procesador de escala de grises — Streamlit")
st.write("Sube una imagen y usa el deslizador para ajustar la intensidad de la escala de grises.")

# Sidebar: opciones
st.sidebar.header("Opciones")
method = st.sidebar.selectbox("Método de conversión a gris", ["Luminosity (recomendado)", "Average"], index=0)
strength = st.sidebar.slider("Intensidad de gris (%)", min_value=0, max_value=100, value=100, step=1)
show_original = st.sidebar.checkbox("Mostrar imagen original", value=True)

# File uploader
uploaded_file = st.file_uploader("Sube una imagen (JPG, PNG, BMP)", type=["jpg","jpeg","png","bmp"])

@st.cache_data
def pil_to_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return buf.getvalue()

@st.cache_data
def to_grayscale_array(img: Image.Image, method: str):
    # Convert to numpy array
    arr = np.array(img.convert('RGB'), dtype=np.float32)
    r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]
    if method == 'Luminosity (recomendado)':
        # weights reflect human perception
        gray = 0.21*r + 0.72*g + 0.07*b
    else:
        gray = (r + g + b) / 3.0
    # return uint8 0-255
    gray_uint8 = np.clip(gray, 0, 255).astype(np.uint8)
    return gray_uint8

if uploaded_file is None:
    st.info("Por favor sube una imagen para empezar. Puedes arrastrar y soltar el archivo aquí.")
    st.stop()

# Load image
image = Image.open(uploaded_file).convert('RGB')

# Show original if requested
col1, col2 = st.columns([1,1])
with col1:
    if show_original:
        st.subheader("Imagen original")
        st.image(image, use_column_width=True)

# Compute grayscale
gray_arr = to_grayscale_array(image, method)
# Convert grayscale array to 3-channel image for blending and display
gray_rgb = np.stack([gray_arr, gray_arr, gray_arr], axis=2)

# Blend according to strength: 0 -> original, 1 -> grayscale
alpha = strength / 100.0
orig_arr = np.array(image, dtype=np.uint8)
processed_arr = (orig_arr * (1.0 - alpha) + gray_rgb * alpha).astype(np.uint8)
processed_img = Image.fromarray(processed_arr)

with col2:
    st.subheader(f"Resultado (Intensidad {strength}%)")
    st.image(processed_img, use_column_width=True)

# Descargar imagen procesada
buf = io.BytesIO()
processed_img.save(buf, format='PNG')
byte_im = buf.getvalue()

st.download_button(label="Descargar imagen procesada (PNG)", data=byte_im, file_name="imagen_gris.png", mime='image/png')

st.markdown("---")
st.markdown("**Consejos:** Si quieres 100% de escala de grises, mueve el deslizador a 100. Si quieres mantener color parcial, usa valores intermedios.")
st.markdown("**Despliegue:** Para publicar, sube este archivo a un repositorio y conecta en https://share.streamlit.io.")
