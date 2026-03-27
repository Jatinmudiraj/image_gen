# Image Generation (SDXL & Animagine XL)

A high-quality image generation suite optimized for **Anime** and **Manhwa** styles. Leveraging Stable Diffusion XL (SDXL) and specialized models like Animagine-XL-3.1 to generate professional-grade illustrations for YouTube context.

---

## 🎨 Features

*   **Subject-Aware Analysis:** Automatically detects if the prompt is about a person, animal, object, or landscape to optimize generation settings.
*   **Dual Mode Support:** Optimized presets for both *Manhwa* (Webtoon) and *Anime* (Classic) styles.
*   **Intelligent Prompt Expansion:** Automatically injects high-quality negative and positive tags based on content types.
*   **GPU Optimization:** Includes sequential CPU offloading and xformers support for maximum VRAM efficiency (capable of running on 10-12GB VRAM cards).
*   **Aspect Ratio Specifics:** Pre-configured for YouTube HD (16:9), Shorts (9:16), and standard portraits/squares.

---

## 🚀 Quick Start (Automated Setup)

Run the following command to set up the environment, install massive ML dependencies, and prepare the project structure:

```bash
chmod +x setup.sh
./setup.sh
```

---

## 🛠️ Configuration

1.  **Select GPU:** Update `gen.py` line 230 (`USE_GPU = "1"`) to target your specific card.
2.  **Edit Prompts:** Add one prompt per line in `prompts.txt`.
3.  **Advanced Options:** Adjust `IMAGES_PER_PROMPT` or `SELECTED_STYLE` in the header configuration section.

---

## 📂 Usage

To start generating images from the provided prompts:

```bash
source img_env/bin/activate
python gen.py
```

All generated files will be saved in the `output/` directory with descriptive names.

---

*Authored and Maintained for Jatin Mudiraj.*
*Powered by Antigravity AI.*
