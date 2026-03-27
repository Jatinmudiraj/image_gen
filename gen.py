# #!/usr/bin/env python3
# """
# ANIME IMAGE GENERATOR FOR YOUTUBE (UPDATED)
# Uses the Animagine XL model for high-quality anime faces.
# """

# from diffusers import StableDiffusionXLPipeline, EulerAncestralDiscreteScheduler
# import torch
# import os
# import hashlib
# import glob
# from datetime import datetime

# # ============= CONFIGURATION =============
# IMAGES_PER_PROMPT = 2
# OUTPUT_FOLDER = "output"
# SELECTED_STYLE = "anime"  # Keep as anime for this model
# ASPECT_RATIO = "youtube_hd"  # Changed to a size recommended by the model

# # MODEL SELECTION - UPDATED TO OPEN-ACCESS MODEL
# MODEL_CONFIGS = {
#     "anime": {
#         "model_id": "cagliostrolab/animagine-xl-3.1",  # Open access, excellent for anime
#         "negative_prompt_addon": "lowres, bad anatomy, bad hands, text, error, missing fingers, extra digit, fewer digits, cropped, worst quality, low quality, jpeg artifacts, signature, watermark, username, blurry",
#         "vae_id": "madebyollin/sdxl-vae-fp16-fix"  # Optional: for better color/face details
#     }
# }

# # Aspect ratio presets aligned with model recommendations
# ASPECT_RATIOS = {
#     "square": (1024, 1024),
#     "youtube_hd": (1280, 720),   # 16:9 - direct 720p, model-friendly resolution
#     "youtube_short": (720, 1280), # 9:16
#     "portrait": (832, 1216),
# }

# # ============= VALIDATION =============
# if SELECTED_STYLE not in MODEL_CONFIGS:
#     print(f"❌ Error: Style '{SELECTED_STYLE}' not supported.")
#     exit(1)

# if ASPECT_RATIO not in ASPECT_RATIOS:
#     ASPECT_RATIO = "youtube_hd"
#     print(f"⚠️  Using default: youtube_hd")

# WIDTH, HEIGHT = ASPECT_RATIOS[ASPECT_RATIO]

# # ============= FUNCTIONS =============
# def get_seed_for_prompt(prompt, style, aspect_ratio):
#     combined = f"{prompt}_{style}_{aspect_ratio}"
#     hash_object = hashlib.md5(combined.encode())
#     seed = int(hash_object.hexdigest(), 16) % (2**32)
#     return seed

# def clean_output_folder():
#     if os.path.exists(OUTPUT_FOLDER):
#         png_files = glob.glob(f"{OUTPUT_FOLDER}/*.png")
#         for f in png_files:
#             os.remove(f)
#     else:
#         os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# # ============= MAIN CODE =============
# def main():
#     print("=" * 50)
#     print("🎨 ANIME IMAGE GENERATOR FOR YOUTUBE (Animagine XL)")
#     print("=" * 50)
    
#     print(f"\n📋 Configuration:")
#     print(f"   • Style: {SELECTED_STYLE}")
#     print(f"   • Model: {MODEL_CONFIGS[SELECTED_STYLE]['model_id']}")
#     print(f"   • Aspect Ratio: {ASPECT_RATIO} ({WIDTH}x{HEIGHT})")
    
#     clean_output_folder()
    
#     # Load prompts
#     try:
#         with open("prompts.txt", "r") as f:
#             prompts = [line.strip() for line in f if line.strip()]
#         print(f"📝 Loaded {len(prompts)} prompts")
#     except FileNotFoundError:
#         print("❌ Error: prompts.txt not found!")
#         return
    
#     # LOAD MODEL - Updated to Animagine XL 3.1
#     print(f"\n🔄 Loading Animagine XL model...")
    
#     try:
#         # For better quality, you can optionally load a separate VAE
#         # vae = AutoencoderKL.from_pretrained(MODEL_CONFIGS[SELECTED_STYLE]["vae_id"], torch_dtype=torch.float16)
        
#         pipe = StableDiffusionXLPipeline.from_pretrained(
#             MODEL_CONFIGS[SELECTED_STYLE]["model_id"],
#             torch_dtype=torch.float16,
#             use_safetensors=True,
#             # vae=vae,  # Uncomment if using separate VAE
#             add_watermarker=False
#         ).to("cuda")
#         print("✅ Model loaded successfully!")
        
#     except Exception as e:
#         print(f"❌ Error loading model: {e}")
#         print("💡 Possible solutions:")
#         print("   1. Check your internet connection")
#         print("   2. Ensure you have enough GPU memory (10-12GB for SDXL)")
#         print("   3. Try: pip install --upgrade diffusers transformers accelerate")
#         return
    
#     # Configure scheduler (Euler Ancestral is recommended for this model)
#     pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
    
#     # Memory optimizations
#     pipe.enable_attention_slicing()
    
#     # Base negative prompt (from model recommendations)
#     base_negative = MODEL_CONFIGS[SELECTED_STYLE]["negative_prompt_addon"]
    
#     # Add aspect ratio specific negatives
#     if "portrait" in ASPECT_RATIO:
#         base_negative += ", cut off body, missing limbs, cropped face"
#     elif "youtube" in ASPECT_RATIO:
#         base_negative += ", portrait orientation, vertical framing"
    
#     # For YouTube aspect ratio, enhance prompt
#     if "youtube" in ASPECT_RATIO:
#         style_addon = ", cinematic composition, wide angle, thumbnail, youtube banner"
#     else:
#         style_addon = ", masterpiece, best quality, absurdres"  # Model's recommended quality tags
    
#     # Add face-specific negative prompts
#     base_negative += ", asymmetric eyes, deformed iris, crooked mouth, bad face"
    
#     # Generation parameters optimized for Animagine XL
#     gen_kwargs = {
#         "negative_prompt": base_negative,
#         "num_inference_steps": 28,      # Recommended for this model[citation:2]
#         "guidance_scale": 6.0,          # Slightly lower for anime (4-7 range)[citation:2]
#         "height": HEIGHT,
#         "width": WIDTH,
#     }
    
#     print(f"\n⚙️  Generation settings:")
#     print(f"   • Steps: {gen_kwargs['num_inference_steps']}")
#     print(f"   • Guidance: {gen_kwargs['guidance_scale']}")
#     print(f"   • Sampler: Euler Ancestral")
    
#     # Generate images
#     print("\n" + "=" * 50)
#     print("🎨 GENERATING IMAGES...")
#     print("=" * 50)
    
#     total_count = 0
    
#     for prompt_idx, prompt in enumerate(prompts):
#         print(f"\n📝 Prompt {prompt_idx + 1}: '{prompt[:50]}...'")
        
#         # === KEY IMPROVEMENT: Use model's recommended prompt structure ===
#         # Format: "1girl, [details], masterpiece, best quality, absurdres"
#         if not prompt.startswith(("1girl", "1boy", "1other")):
#             # Add character count if not specified
#             final_prompt = f"1girl, {prompt}{style_addon}, masterpiece, best quality, absurdres"
#         else:
#             final_prompt = f"{prompt}{style_addon}, masterpiece, best quality, absurdres"
        
#         # Add face-specific enhancements for better results
#         if "face" in prompt.lower() or "portrait" in prompt.lower():
#             final_prompt += ", face focus, symmetrical face, perfect eyes, detailed facial features"
        
#         for img_idx in range(IMAGES_PER_PROMPT):
#             # Consistent seed
#             seed = get_seed_for_prompt(prompt, SELECTED_STYLE, ASPECT_RATIO)
#             generator = torch.Generator(device="cuda").manual_seed(seed)
            
#             print(f"   🖼️  Generating (Seed: {seed})...")
            
#             try:
#                 image = pipe(
#                     final_prompt,
#                     generator=generator,
#                     **gen_kwargs
#                 ).images[0]
                
#                 # Save
#                 filename = f"{OUTPUT_FOLDER}/anime_yt_{prompt_idx}_{seed}.png"
#                 image.save(filename)
                
#                 total_count += 1
#                 print(f"   ✅ Saved: {filename}")
                
#             except torch.cuda.OutOfMemoryError:
#                 print("   ❌ Out of memory! Try smaller dimensions:")
#                 print("   🔄 Change to: youtube_hd (1280x720) or square (1024x1024)")
#                 return
#             except Exception as e:
#                 print(f"   ❌ Error: {str(e)[:100]}...")
#                 continue
    
#     print("\n" + "=" * 50)
#     print(f"✅ COMPLETE! Generated {total_count} images")
#     print(f"📁 Output: {os.path.abspath(OUTPUT_FOLDER)}")
#     print("\n💡 For best anime face results:")
#     print("   • Start prompts with '1girl, ' or '1boy, '[citation:2]")
#     print("   • Include 'face focus, symmetrical face' in prompts")
#     print("   • End with 'masterpiece, best quality, absurdres'[citation:2]")
#     print("=" * 50)

# if __name__ == "__main__":
#     main()
#!/usr/bin/env python3
"""
SMART IMAGE GENERATOR - Only adds characters when explicitly requested
Generates anime images for YouTube with intelligent prompt analysis
"""

from diffusers import StableDiffusionXLPipeline, EulerAncestralDiscreteScheduler
import torch
import os
import hashlib
import glob
import re
from datetime import datetime

# ============= CONFIGURATION =============
IMAGES_PER_PROMPT = 2
OUTPUT_FOLDER = "output"
SELECTED_STYLE = "manhwa"
ASPECT_RATIO = "youtube_hd"

# ============= GPU CONFIGURATION =============
USE_GPU = "1"  # Target GPU 1 (best free VRAM)

# Aspect ratio presets
ASPECT_RATIOS = {
    "square": (1024, 1024),
    "youtube_hd": (1152, 648),
    "youtube_short": (648, 1152),
    "portrait": (768, 1152),
    "wide_landscape": (1280, 544),
}

# Initialize WIDTH and HEIGHT
if ASPECT_RATIO in ASPECT_RATIOS:
    WIDTH, HEIGHT = ASPECT_RATIOS[ASPECT_RATIO]
else:
    print(f"⚠️  Aspect ratio '{ASPECT_RATIO}' not found. Using 'youtube_hd'")
    ASPECT_RATIO = "youtube_hd"
    WIDTH, HEIGHT = ASPECT_RATIOS[ASPECT_RATIO]

# MODEL SELECTION
MODEL_CONFIGS = {
    "anime": {
        "model_id": "Linaqruf/animagine-xl",
        "negative_prompt_addon": "lowres, bad anatomy, bad hands, text, error, missing fingers, extra digit, fewer digits, cropped, worst quality, low quality, jpeg artifacts, signature, watermark, username, blurry, extra limbs, extra heads, merged bodies, conjoined, overlapping",
    },
    "manhwa": {
        "model_id": "Linaqruf/animagine-xl",
        "vae_id": "madebyollin/sdxl-vae-fp16-fix",
        "negative_prompt_addon": "lowres, bad anatomy, bad hands, text, error, missing fingers, extra digit, fewer digits, cropped, worst quality, low quality, jpeg artifacts, signature, watermark, username, blurry, extra limbs, extra heads, merged bodies, conjoined, overlapping, sketches, monochrome, grayscale, simple background, depth of field, bokeh, out of focus, messy",
    }
}

# ============= SMART PROMPT ANALYSIS =============
def analyze_prompt_subject(prompt):
    """
    Analyze what the prompt is about
    Returns: (subject_type, character_prefix, count)
    subject_type: "person", "animal", "object", "landscape", "abstract"
    character_prefix: "" if not a person, otherwise "1girl", "2boys", etc.
    count: number of main subjects
    """
    prompt_lower = prompt.lower()
    
    # Keywords for different subject types
    person_keywords = [
        r'\bman\b', r'\bmale\b', r'\bboy\b', r'\bmen\b', r'\bboys\b', 
        r'\bguy\b', r'\bguys\b', r'\bmales\b', r'\bfather\b', r'\bhusband\b',
        r'\bson\b', r'\bbrother\b', r'\bking\b', r'\bprince\b', r'\bsir\b',
        r'\bwoman\b', r'\bfemale\b', r'\bgirl\b', r'\bwomen\b', r'\bgirls\b',
        r'\blady\b', r'\bladies\b', r'\bfemales\b', r'\bmother\b', r'\bwife\b',
        r'\bdaughter\b', r'\bsister\b', r'\bqueen\b', r'\bprincess\b', r'\bmadam\b',
        r'\bperson\b', r'\bpeople\b', r'\bcharacter\b', r'\bcharacters\b',
        r'\bhuman\b', r'\bhumans\b', r'\bchild\b', r'\bchildren\b', r'\bbaby\b',
        r'\bkid\b', r'\bkids\b', r'\bteen\b', r'\bteenager\b'
    ]
    
    animal_keywords = [
        r'\banimal\b', r'\banimals\b', r'\bcat\b', r'\bcats\b', r'\bdog\b', r'\bdogs\b',
        r'\bbird\b', r'\bbirds\b', r'\bfish\b', r'\bfishes\b', r'\blion\b', r'\blions\b',
        r'\btiger\b', r'\btigers\b', r'\bbear\b', r'\bbears\b', r'\bwolf\b', r'\bwolves\b',
        r'\bfox\b', r'\bfoxes\b', r'\brabbit\b', r'\brabbits\b', r'\bdeer\b', r'\bhorse\b',
        r'\bhorse\b', r'\belephant\b', r'\bmonkey\b', r'\bsnake\b', r'\bdragon\b',
        r'\bunicorn\b', r'\bphoenix\b', r'\bcreature\b', r'\bcreatures\b'
    ]
    
    object_keywords = [
        r'\bobject\b', r'\bobjects\b', r'\bitem\b', r'\bitems\b', r'\bthing\b', r'\bthings\b',
        r'\bcar\b', r'\bcars\b', r'\bbuilding\b', r'\bbuildings\b', r'\bhouse\b', r'\bhouses\b',
        r'\bcastle\b', r'\bcastles\b', r'\btree\b', r'\btrees\b', r'\bflower\b', r'\bflowers\b',
        r'\bsword\b', r'\bswords\b', r'\bshield\b', r'\bshields\b', r'\bweapon\b', r'\bweapons\b',
        r'\bbook\b', r'\bbooks\b', r'\bfood\b', r'\bfoods\b', r'\bdish\b', r'\bdishes\b',
        r'\bvehicle\b', r'\bvehicles\b', r'\bmachine\b', r'\bmachines\b', r'\brobot\b', r'\brobots\b'
    ]
    
    landscape_keywords = [
        r'\blandscape\b', r'\blandscapes\b', r'\bscenery\b', r'\bscene\b', r'\bscenes\b',
        r'\bmountain\b', r'\bmountains\b', r'\briver\b', r'\brivers\b', r'\bocean\b', r'\boceans\b',
        r'\bsea\b', r'\bseas\b', r'\bforest\b', r'\bforests\b', r'\bdesert\b', r'\bdeserts\b',
        r'\bcity\b', r'\bcities\b', r'\btown\b', r'\btowns\b', r'\bvillage\b', r'\bvillages\b',
        r'\bsky\b', r'\bskies\b', r'\bcloud\b', r'\bclouds\b', r'\bsunset\b', r'\bsunrise\b',
        r'\bwaterfall\b', r'\bwaterfalls\b', r'\bvalley\b', r'\bvalleys\b', r'\bmeadow\b', r'\bmeadows\b'
    ]
    
    # Count occurrences of each type
    person_count = sum(len(re.findall(pattern, prompt_lower)) for pattern in person_keywords)
    animal_count = sum(len(re.findall(pattern, prompt_lower)) for pattern in animal_keywords)
    object_count = sum(len(re.findall(pattern, prompt_lower)) for pattern in object_keywords)
    landscape_count = sum(len(re.findall(pattern, prompt_lower)) for pattern in landscape_keywords)
    
    # Determine main subject type
    counts = {
        "person": person_count,
        "animal": animal_count,
        "object": object_count,
        "landscape": landscape_count
    }
    
    main_subject = max(counts, key=counts.get)
    
    # If no clear subject (all counts are 0), treat as abstract/conceptual
    if sum(counts.values()) == 0:
        return "abstract", "", 1
    
    # If person is the main subject, analyze gender and count
    if main_subject == "person":
        # Determine gender
        male_keywords = [r'\bman\b', r'\bmale\b', r'\bboy\b', r'\bmen\b', r'\bboys\b', r'\bguy\b', r'\bguys\b']
        female_keywords = [r'\bwoman\b', r'\bfemale\b', r'\bgirl\b', r'\bwomen\b', r'\bgirls\b', r'\blady\b', r'\bladies\b']
        
        male_count = sum(len(re.findall(pattern, prompt_lower)) for pattern in male_keywords)
        female_count = sum(len(re.findall(pattern, prompt_lower)) for pattern in female_keywords)
        
        # Determine count
        count_patterns = [
            (r'(\d+)\s*(?:person|people|character|man|men|woman|women|girl|boy)', 1),
            (r'(two|three|four|five|six|seven|eight|nine|ten)\s+(?:people|persons|characters)', 2),
            (r'group of', 3), (r'crowd of', 5), (r'pair of', 2), (r'couple', 2),
            (r'solo\b', 1), (r'single\b', 1), (r'alone\b', 1)
        ]
        
        count = 1
        for pattern, multiplier in count_patterns:
            matches = re.findall(pattern, prompt_lower)
            if matches:
                if pattern == r'(\d+)\s*(?:person|people|character|man|men|woman|women|girl|boy)':
                    count = int(matches[0])
                    break
                else:
                    number_words = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 
                                   'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
                    for match in matches:
                        if isinstance(match, tuple):
                            for word in match:
                                if word in number_words:
                                    count = number_words[word]
                                    break
                        else:
                            if match in number_words:
                                count = number_words[match]
                    break
        
        # Create character prefix
        if count == 1:
            if male_count > female_count:
                char_prefix = "1boy"
            elif female_count > male_count:
                char_prefix = "1girl"
            else:
                # Neutral or unspecified gender
                char_prefix = "1person"
        else:
            if male_count > female_count:
                char_prefix = f"{count}boys" if count > 1 else "1boy"
            elif female_count > male_count:
                char_prefix = f"{count}girls" if count > 1 else "1girl"
            else:
                char_prefix = f"{count}people"
        
        return "person", char_prefix, count
    else:
        # Not a person subject
        return main_subject, "", 1

def limit_tokens(prompt, limit=55):
    """
    Ensures the prompt stays within the 77-token CLIP limit.
    Uses a word-count approximation (55 words is safe for ~75 tokens).
    """
    words = prompt.replace(",", " , ").split()
    if len(words) <= limit:
        return prompt
        
    # Trim from the end but keep it readable
    trimmed_words = words[:limit]
    # Clean up trailing comma if any
    if trimmed_words[-1] == ",":
        trimmed_words = trimmed_words[:-1]
        
    result = " ".join(trimmed_words).replace(" , ", ", ")
    return result

def enhance_prompt_based_on_subject(prompt, subject_type, char_prefix, count, current_width, current_height):
    """
    Enhance prompt based on subject type with token limits
    Returns: (enhanced_prompt, new_width, new_height)
    """
    enhancements = []
    new_width, new_height = current_width, current_height
    
    # QUALITY TAGS (Simplified for Manhwa)
    if SELECTED_STYLE == "manhwa":
        enhancements.append("manhwa style, webtoon, masterpiece, 8k, vibrant, detailed art")
    else:
        enhancements.append("masterpiece, best quality, absurdres, highly detailed")
    
    # SUBJECT-SPECIFIC ENHANCEMENTS
    if subject_type == "person":
        if count == 1:
            enhancements.append("symmetrical face, perfect eyes, detailed facial features")
        elif count > 1:
            enhancements.append(f"{count} distinct faces, well-separated")
            if count >= 3 and ASPECT_RATIO == "youtube_hd":
                new_width, new_height = ASPECT_RATIOS["wide_landscape"]
    
    elif subject_type == "animal":
        enhancements.append("detailed fur, natural pose")
    
    elif subject_type == "object":
        enhancements.append("detailed texture, clean edges")
    
    elif subject_type == "landscape":
        enhancements.append("epic scale, wide angle, cinematic landscape")
    
    elif subject_type == "abstract":
        # Streamlined abstract tags
        enhancements.append("artistic interpretation, vibrant colors")
    
    # ASPECT RATIO SPECIFIC
    if "youtube" in ASPECT_RATIO:
        enhancements.append("cinematic, thumbnail")
    
    # Build final prompt
    if char_prefix:
        base = f"{char_prefix}, {prompt}"
    else:
        base = prompt
    
    if enhancements:
        full_expanded = f"{base}, " + ", ".join(enhancements)
    else:
        full_expanded = base
        
    # Safely limit tokens to 75
    safe_prompt = limit_tokens(full_expanded, 75)
    
    return safe_prompt, new_width, new_height

def get_seed_for_prompt(prompt, style, aspect_ratio):
    combined = f"{prompt}_{style}_{aspect_ratio}"
    hash_object = hashlib.md5(combined.encode())
    seed = int(hash_object.hexdigest(), 16) % (2**32)
    return seed

def clean_output_folder():
    if os.path.exists(OUTPUT_FOLDER):
        png_files = glob.glob(f"{OUTPUT_FOLDER}/*.png")
        for f in png_files:
            os.remove(f)
    else:
        os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def select_gpu():
    """Select GPU based on configuration"""
    if USE_GPU == "cpu":
        print("   ⚙️  Using CPU (slow but works)")
        return "cpu"
    
    if torch.cuda.is_available():
        try:
            selected_gpu = int(USE_GPU)
            if selected_gpu >= torch.cuda.device_count():
                print(f"   ⚠️  GPU {selected_gpu} not available, using GPU 0")
                selected_gpu = 0
        except ValueError:
            selected_gpu = 0
        
        torch.cuda.set_device(selected_gpu)
        gpu_name = torch.cuda.get_device_name(selected_gpu)
        gpu_memory = torch.cuda.get_device_properties(selected_gpu).total_memory / 1024**3
        print(f"   📊 GPU {selected_gpu}: {gpu_name} ({gpu_memory:.1f}GB)")
        
        return f"cuda:{selected_gpu}"
    else:
        print("   ⚠️  No CUDA GPU available, using CPU")
        return "cpu"

def get_max_memory():
    """Get max memory for each GPU for device_map"""
    if not torch.cuda.is_available():
        return None
    
    max_memory = {}
    for i in range(torch.cuda.device_count()):
        if i == 0:
            max_memory[i] = "0MiB"  # Avoid heavily used GPU 0
        else:
            # Use 80% of reported free memory for safety
            # Previous checks showed ~2.8GB free on GPU 1 and 2
            max_memory[i] = "2400MiB"
        
    # Also include CPU memory as a fallback
    max_memory["cpu"] = "24GiB"
    return max_memory

def cleanup_memory():
    """Clean up GPU memory"""
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.synchronize()

# ============= MAIN CODE =============
def main():
    global WIDTH, HEIGHT
    
    print("=" * 60)
    print("🎨 SMART IMAGE GENERATOR - Subject-Aware Generation")
    print("=" * 60)
    
    # Select GPU
    print(f"\n🔍 GPU Selection:")
    device = select_gpu()
    
    print(f"\n📋 Configuration:")
    print(f"   • Style: {SELECTED_STYLE}")
    print(f"   • Model: {MODEL_CONFIGS[SELECTED_STYLE]['model_id']}")
    print(f"   • Device: {device}")
    print(f"   • Aspect Ratio: {ASPECT_RATIO} ({WIDTH}x{HEIGHT})")
    print(f"   • Images per prompt: {IMAGES_PER_PROMPT}")
    
    clean_output_folder()
    
    # Load prompts
    try:
        with open("prompts.txt", "r") as f:
            prompts = [line.strip() for line in f if line.strip()]
        print(f"📝 Loaded {len(prompts)} prompts")
    except FileNotFoundError:
        print("❌ Error: prompts.txt not found!")
        print("💡 Create prompts.txt with one prompt per line")
        return
    
    # LOAD MODEL
    print(f"\n🔄 Loading model...")
    
    try:
        cleanup_memory()
        
        load_dtype = torch.float32 if device == "cpu" else torch.float16
        
        # Load VAE if specified (fixes stability issues in half precision)
        vae = None
        if "vae_id" in MODEL_CONFIGS[SELECTED_STYLE]:
            from diffusers import AutoencoderKL
            print(f"   📦 Loading stable VAE: {MODEL_CONFIGS[SELECTED_STYLE]['vae_id']}")
            vae = AutoencoderKL.from_pretrained(
                MODEL_CONFIGS[SELECTED_STYLE]["vae_id"], 
                torch_dtype=load_dtype
            )

        # Load on CPU first to save VRAM, then offload sequentially
        pipe = StableDiffusionXLPipeline.from_pretrained(
            MODEL_CONFIGS[SELECTED_STYLE]["model_id"],
            vae=vae,
            torch_dtype=load_dtype,
            use_safetensors=True,
            add_watermarker=False
        )
        
        # Stability Fix: Ensure UNet is fully in half precision to avoid bias errors
        if device != "cpu":
            pipe.unet.to(dtype=torch.float16)
            
        print("✅ Model loaded successfully!")
        
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        print("\n💡 Try these solutions:")
        print("   1. Set USE_GPU = 'cpu' to use CPU (slow but works)")
        print("   2. Check your internet connection")
        print("   3. Ensure you have enough disk space for the model (~10GB)")
        return
    
    # Configure scheduler
    pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
    
    # Enable memory optimizations
    if device != "cpu":
        pipe.enable_attention_slicing()
        pipe.enable_vae_slicing()
        # Sequential offload is the MOST memory efficient (loads 1 layer at a time)
        pipe.enable_sequential_cpu_offload(gpu_id=int(USE_GPU) if USE_GPU.isdigit() else 0)
    
    try:
        pipe.enable_xformers_memory_efficient_attention()
        print("   ✅ Xformers enabled for better memory efficiency")
    except:
        print("   ℹ️  Xformers not available, using standard attention")
    
    # Base negative prompt (adjusted based on subject)
    base_negative = MODEL_CONFIGS[SELECTED_STYLE]["negative_prompt_addon"]
    
    # Generate images
    print("\n" + "=" * 60)
    print("🎨 GENERATING IMAGES...")
    print("=" * 60)
    
    total_count = 0
    
    for prompt_idx, prompt in enumerate(prompts):
        print(f"\n📝 Prompt {prompt_idx + 1}/{len(prompts)}: '{prompt}'")
        
        # Analyze prompt subject
        subject_type, char_prefix, count = analyze_prompt_subject(prompt)
        
        print(f"   📊 Analysis: Subject={subject_type}, Characters={char_prefix if char_prefix else 'none'}")
        
        # Enhance prompt based on subject
        final_prompt, img_width, img_height = enhance_prompt_based_on_subject(
            prompt, subject_type, char_prefix, count, WIDTH, HEIGHT
        )
        
        # Adjust negative prompt based on subject
        subject_negative = base_negative
        if subject_type == "person":
            subject_negative += ", cloned faces, identical faces, hidden faces, poorly drawn faces"
        elif subject_type == "animal":
            subject_negative += ", human, person, man, woman, girl, boy"
        elif subject_type in ["object", "landscape"]:
            subject_negative += ", person, human, man, woman, girl, boy, face, body"
        
        # Adjust parameters based on subject - Reverted to 25 steps for performance
        if SELECTED_STYLE == "manhwa":
            guidance_scale = 7.0
            num_inference_steps = 25
        else:
            guidance_scale = 7.0
            num_inference_steps = 25
        
        if subject_type == "person" and SELECTED_STYLE != "manhwa":
            if count > 1:
                guidance_scale = 7.5
                num_inference_steps = 30
                if count >= 3:
                    num_inference_steps = 35
        elif subject_type == "landscape" and SELECTED_STYLE != "manhwa":
            guidance_scale = 6.5  # Slightly lower for more creative landscapes
        elif subject_type == "abstract" and SELECTED_STYLE != "manhwa":
            guidance_scale = 8.0  # Higher for better adherence to abstract concepts
        
        for img_idx in range(IMAGES_PER_PROMPT):
            seed = get_seed_for_prompt(prompt, SELECTED_STYLE, f"{ASPECT_RATIO}_{img_idx}")
            generator = torch.Generator(device=device).manual_seed(seed)
            
            print(f"   🖼️  Generating {img_idx + 1}/{IMAGES_PER_PROMPT} (Seed: {seed})...")
            
            try:
                image = pipe(
                    final_prompt,
                    negative_prompt=subject_negative,
                    generator=generator,
                    num_inference_steps=num_inference_steps,
                    guidance_scale=guidance_scale,
                    height=img_height,
                    width=img_width
                ).images[0]
                
                # Create descriptive filename
                safe_subject = subject_type[:10]
                safe_prompt = "".join(c for c in prompt[:20] if c.isalnum() or c in (' ', '-', '_')).rstrip()
                if char_prefix:
                    filename = f"{OUTPUT_FOLDER}/{prompt_idx+1:03d}_{char_prefix}_{seed}.png"
                else:
                    filename = f"{OUTPUT_FOLDER}/{prompt_idx+1:03d}_{safe_subject}_{seed}.png"
                
                image.save(filename)
                total_count += 1
                print(f"   ✅ Saved: {os.path.basename(filename)}")
                
                # Clear memory every few generations
                if img_idx % 2 == 0:
                    cleanup_memory()
                
            except torch.cuda.OutOfMemoryError:
                print("   ❌ Out of memory! Trying smaller image...")
                try:
                    image = pipe(
                        final_prompt,
                        negative_prompt=subject_negative,
                        generator=generator,
                        num_inference_steps=20,
                        guidance_scale=guidance_scale,
                        height=img_height // 2,
                        width=img_width // 2
                    ).images[0]
                    
                    filename = f"{OUTPUT_FOLDER}/SMALL_{prompt_idx+1:03d}_{seed}.png"
                    image.save(filename)
                    total_count += 1
                    print(f"   ✅ Saved smaller image: {os.path.basename(filename)}")
                except:
                    print("   ❌ Failed even with smaller size, skipping...")
                continue
            except Exception as e:
                print(f"   ❌ Error: {str(e)[:80]}...")
                continue
    
    print("\n" + "=" * 60)
    print(f"✅ GENERATION COMPLETE!")
    print(f"📊 Summary:")
    print(f"   • Total images: {total_count}")
    print(f"   • Device used: {device}")
    print(f"   • Output folder: {os.path.abspath(OUTPUT_FOLDER)}")
    print("\n💡 PROMPT EXAMPLES FOR DIFFERENT SUBJECTS:")
    print("   Person: 'a handsome anime man with short black hair'")
    print("   Animal: 'a majestic dragon flying over mountains'")
    print("   Object: 'a futuristic spaceship in orbit'")
    print("   Landscape: 'a beautiful sunset over a fantasy forest'")
    print("   Abstract: 'colorful geometric patterns in motion'")
    print("=" * 60)

if __name__ == "__main__":
    main()