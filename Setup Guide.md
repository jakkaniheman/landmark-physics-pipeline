# Automated 3D Landmark Physics Pipeline — Complete Setup & Operations Manual

**Target Architecture:** Path A (Headless Blender Cycles 3D Physics on Cloud GPUs)

**Local Environment:** Windows Work Laptop (Python installed, zero admin rights required) + Antigravity Pro + Claude Desktop Pro

**Design Mandates:** Zero Commercial Licensing Risk · No Local Docker Desktop · Self-Terminating Cost Controls · 30+ Videos/Month Automation

---

## 1. Complete Subscriptions, Accounts & Cost Ledger

Set up only the accounts listed below. Do not upgrade any paid tier until you pass **Gate 4 (Cloud Smoke Test)** and publish your first 10 test videos.

### A. Existing Subscriptions (Already Owned)

| Service | Current Plan | Role in This Pipeline | Added Cost |
| --- | --- | --- | --- |
| **Antigravity Pro** | Active | Pipeline IDE: writing/debugging Python validators, Dockerfiles, GitHub Actions YAML, RunPod API scripts, and running local CLI tests. | $0 (existing) |
| **Claude Desktop Pro** | Active | 3D Scene Director & Visual QA: inspecting local viewport angles via MCP and reviewing your 3 still lighting frames before cloud rendering. | $0 (existing) |

### B. Mandatory Free Accounts & Software ($0/month)

| Service / Tool | Tier / License | Exact Purpose | Monthly Cost |
| --- | --- | --- | --- |
| **Blender 5.2 LTS (Portable ZIP)** | GNU GPLv3 (Free commercial use) | Stable Long-Term Support engine (point release 5.2.5 as of Dec 2026) for local scene prep and cloud Linux rendering. | $0 |
| **GitHub (Personal Account)** | Free Tier | Hosts your private pipeline code, runs **GitHub Actions** (2,000 free Linux build min/mo) to build Docker images, and stores images in **GHCR**. | $0 |
| **Cloudflare R2** | Free Tier (10 GB storage, $0 egress) | Stores CC0 `.blend` landmarks, HDRIs, audio, and finished MP4s. Egress is permanently free. *(Paid overage moves to $0.0185/GB-mo starting Jan 1, 2027 for new accounts—auto-delete keeps you at $0.)* | $0 |
| **Asset Libraries (CC0 Only)** | CC0 1.0 Public Domain | **Sketchfab** (strictly CC0 filter), **Smithsonian Open Access**, **Poly Haven** (HDRIs/textures), **ambientCG**, **Freesound.org** (CC0 filter). | $0 |
| **Google Cloud Console** | Free (YouTube Data API v3) | Automated YouTube Shorts & compilation uploads. Free default quota gives **100 `videos.insert` calls/day**. | $0 |
| **Meta Developer + IG Creator** | Free (Instagram Graph API) | Automated Reels publishing via a free Instagram Professional/Creator account linked to a Facebook Page. | $0 |
| **Telegram Bot API** | Free | Sends finished video previews to your phone with 1-click `[Approve]` / `[Reject]` buttons. | $0 |

### C. Pay-As-You-Go Compute & Optional Paid Subscriptions

| Service | Plan / Rate | Exact Purpose | Estimated Monthly Cost |
| --- | --- | --- | --- |
| **RunPod (Cloud GPU Pods)** | Prepaid Pay-As-You-Go (No subscription) | Ephemeral **RTX 3090** (24 GB VRAM, 16 vCPU, 125 GB RAM) at **$0.22/hr** Community Cloud ($0.50/hr Secure), or **RTX 4090** ($0.89/hr Secure; lower on Community). | **$6 – $15/mo** (30 Shorts) |
| **VPS for Self-Hosted n8n** | **Option 1:** Oracle Cloud Always Free ARM VM<br>

<br>**Option 2:** Hetzner / DigitalOcean VPS | Runs n8n Community Edition (free for internal business automation) + FFmpeg audio muxing & compilation stitching 24/7. | **$0/mo** (Oracle)<br>

<br>**$4 – $6/mo** (VPS) |
| **Custom Domain (Optional)** | Namecheap / Cloudflare Registrar | Gives your n8n VPS a clean HTTPS URL (`[https://n8n.yourdomain.com](https://n8n.yourdomain.com)`) required for external webhooks and OAuth callbacks. | **~$1/mo** ($10–$12/yr) |
| **ElevenLabs (Optional Audio)** | **Starter Plan** ($6/mo monthly, or $5/mo billed at $60/yr) | **Only if using AI SFX.** Includes 30,000 credits/mo + **Commercial License**. Sound Effects cost 200 credits per generation (40 credits/sec manual). **Never use Free tier on monetized channels**. | **$0/mo** (CC0 audio)<br>

<br>**$6/mo** (Starter AI) |
| **LLM API (Optional Metadata)** | Gemini / OpenAI Pay-As-You-Go | Auto-generates viral titles, descriptions, tags, and JSON render queues inside n8n. | **$0 – $2/mo** |

### D. Total Monthly Operating Budget (30 Videos/Month)

*Assumes 15 fluid simulations (~75 min each) + 15 rigid-body ball/domino simulations (~25 min each) = ~25 GPU hours/month.*

* **Ultra-Lean Stack:** **$6 – $13 / month** (~₹550 – ₹1,150/mo) — RunPod Community Cloud + Cloudflare R2 Free + Oracle Free VM + Freesound CC0 audio.
* **Automated Pro Stack:** **$22 – $35 / month** (~₹1,900 – ₹3,000/mo) — RunPod RTX 3090/4090 + $5 VPS + Domain + ElevenLabs Starter ($6/mo) + LLM API.

---

## 2. Legal, Licensing & Work-Device Compliance Protocol

Follow these four non-negotiable rules from Day 1 so your channel never faces copyright strikes, demonetization, or corporate IT issues.

1. **Work Laptop Isolation Rule:**
* Review your employer's Acceptable Use and IP policies before creating monetized assets on a company machine.
* Install **zero admin software** (no Docker Desktop, no Blender `.msi` installer).
* Store all code, `.blend` templates, and API keys inside **personal accounts** (personal GitHub, personal Cloudflare R2, personal RunPod)—never sync to work OneDrive/Google Drive.


2. **Banned Data Sources (Strict Prohibition):**
* **NO Google Photorealistic 3D Tiles (Blosm Google Mode):** Scraping/exporting Google Maps 3D geometry into rendered commercial videos violates Google Maps Platform Terms of Service.
* **NO CC-BY-NC, Editorial-Only, or Free-Tier ElevenLabs assets** on any monetized video.
* **Optional City Context:** If you add background street blocks via Blosm **OpenStreetMap (OSM) Mode ONLY** (ODbL license), automatically append `Map data © OpenStreetMap contributors` in every video description.


3. **Landmark IP Whitelist vs. Blacklist:**
* **SAFE (Public Domain Historic Monuments — Use These):** Eiffel Tower **(DAYTIME ONLY)**, Roman Colosseum, Taj Mahal, Great Pyramids & Sphinx, Leaning Tower of Pisa, Statue of Liberty, Big Ben (Elizabeth Tower), Parthenon, Stonehenge, Arc de Triomphe, Brandenburg Gate, Roman Pantheon.
* **BLACKLIST (Copyright/Trademark Risk — Never Use):** Eiffel Tower at Night (lighting copyright), Louvre Pyramid, Empire State Building, Hollywood Sign, Sydney Opera House, London Eye, The Shard, The Gherkin, Atomium, Neuschwanstein Castle.


4. **Mandatory Asset Audit Log (`licenses/asset_audit_log.csv`):**
Record every downloaded file before uploading to R2:
```csv
filename,asset_type,source_platform,source_url,license,author,date_added
colosseum_cc0.blend,landmark,Sketchfab,https://sketchfab.com/3d-models/EXAMPLE,CC0,CreatorName,2026-12-12
golden_hour_4k.exr,hdri,PolyHaven,https://polyhaven.com/a/EXAMPLE,CC0,PolyHaven,2026-12-12
thick_mud_pour_01.wav,audio,Freesound,https://freesound.org/s/EXAMPLE,CC0,SoundAuthor,2026-12-12

```



---

## 3. Phase 1 — Local Windows Laptop Setup (Zero Admin Rights)

### Step 3.1: Create Your Project Workspace

Open PowerShell (standard user, no Administrator needed) and create your clean workspace:

```powershell
mkdir "$HOME\landmark-physics-pipeline"
cd "$HOME\landmark-physics-pipeline"
mkdir assets\landmarks, assets\hdris, assets\templates, assets\audio_cc0, licenses, scripts, cloud, .github\workflows

```

### Step 3.2: Install Blender 5.2 LTS Portable

1. Go to `[https://www.blender.org/download/lts/](https://www.blender.org/download/lts/)` and download the **Windows Portable (`.zip`)** build of **Blender 5.2 LTS** (currently 5.2.5). *(Stick to 5.2 LTS rather than 5.3 for 2-year headless API stability.)*
2. Extract the `.zip` into `C:\Users\YOUR_USERNAME\Apps\blender-5.2-lts\`.
3. Verify headless CLI works in PowerShell:
```powershell
& "$HOME\Apps\blender-5.2-lts\blender.exe" --version

```


4. Launch `blender.exe` once, open **Edit → Preferences → Save & Load**, and confirm **Auto Run Python Scripts** is **UNCHECKED** (protects your work laptop when opening downloaded `.blend` files).

### Step 3.3: Install & Harden `mcp-for-blender` (Antigravity Pro + Claude Desktop Pro)

Because `mcp-for-blender` had security advisories in older builds (CVE-2026-66004 fixed in 1.6.5, and safe-mode bypasses reported on versions up to 2.0.0), **always install version 2.5.0 or newer**, enable Safe Mode, and keep manual tool approval ON.

1. **Install via your existing Python (corporate-safe — avoids blocked `winget`/PowerShell installers)**:
```powershell
py -m pip install --user "mcp-for-blender>=2.5.0"
py -m blender_mcp install-addon

```


*(If you prefer `uv` and your laptop allows it, run `winget install --id=astral-sh.uv -e` then `uvx mcp-for-blender==2.5.0 install-addon`.)*
2. **Enable Add-on in Portable Blender:**
* Open Portable Blender → **Edit → Preferences → Add-ons** → search **MCP for Blender** → tick the checkbox.
* Press **N** in the 3D Viewport → open the **MCP for Blender** tab → **uncheck** third-party auto-downloaders (Poly Haven / Sketchfab / Hyper3D) so the local agent cannot make unreviewed network downloads.
* Click **Start MCP Server** (binds locally to `127.0.0.1:9876`).


3. **Configure Claude Desktop Pro:**
* Open **Claude Desktop → Settings → Developer → Edit Config** (`claude_desktop_config.json`) and paste:


```json
{
  "mcpServers": {
    "blender": {
      "command": "py",
      "args": ["-m", "blender_mcp"],
      "env": {
        "BLENDER_HOST": "127.0.0.1",
        "BLENDER_PORT": "9876",
        "BLENDER_MCP_SAFE_MODE": "1"
      }
    }
  }
}

```


* Fully quit Claude Desktop from the Windows system tray and reopen it.


4. **Configure Antigravity Pro:**
* Open **Antigravity Pro → Manage MCP Servers → View raw config** and paste the exact same JSON block above.
* Keep MCP execution in **Ask / Approval mode** so you visually inspect any `execute_blender_code` call before running it.
* **Rule:** Connect only **one** AI app (Antigravity OR Claude Desktop) to Blender at a time.



---

## 4. Phase 2 — Cloud Storage, GPU Account & Cloud Docker Build

### Step 4.1: Configure Cloudflare R2 ($0/month)

1. Log in to a personal **Cloudflare** account → **R2 Object Storage** → activate R2.
2. Create two buckets:
* `landmark-assets` (permanent CC0 models, HDRIs, templates, CC0 SFX)
* `render-outputs` (raw rendered MP4s and logs)


3. Set the **Free-Tier Protection Rule** on `render-outputs`:
* Open `render-outputs` → **Settings → Object Lifecycle Rules → Add Rule**.
* Name: `auto-delete-30d` · Action: **Delete uploaded objects after 30 days**.


4. Create an **R2 API Token**:
* Go to **R2 → Manage R2 API Tokens → Create API Token**.
* Permissions: **Object Read & Write** · Specify buckets: `landmark-assets` and `render-outputs`.
* Save these 4 values in your personal password manager (never commit to Git):
* `R2_ACCOUNT_ID`
* `R2_ACCESS_KEY_ID`
* `R2_SECRET_ACCESS_KEY`
* `R2_ENDPOINT` (`https://YOUR_ACCOUNT_ID.r2.cloudflarestorage.com`)





### Step 4.2: Configure RunPod with a Hard Spend Cap

1. Create a personal **RunPod** account at `[https://www.runpod.io](https://www.runpod.io)`.
2. Go to **Billing** → add **$10 to $15 prepaid credit**. Keep **Auto-Pay / Auto-Reload OFF** during setup and testing so a bug can never exceed $15.
3. Go to **Settings → API Keys → Create API Key** with the **`pods:write`** scope. Save as `RUNPOD_API_KEY`.

### Step 4.3: Build the Headless Cloud GPU Image via GitHub Actions (Zero Local Docker)

1. Create a **private** repository on your personal GitHub account named `landmark-physics-pipeline`.
2. Create `cloud/Dockerfile` in Antigravity Pro:
```dockerfile
FROM nvidia/cuda:12.4.1-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV BLENDER_VERSION=5.2.5
ENV BLENDER_MAJOR=5.2

# Install minimal Linux headless GL/X11 libs, FFmpeg, curl, rclone
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl xz-utils unzip ffmpeg \
    libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libglu1-mesa \
    libsm6 libxext6 libgomp1 libegl1 libxkbcommon0 \
    && rm -rf /var/lib/apt/lists/*

# Install rclone for fast $0-egress Cloudflare R2 transfers
RUN curl -fsSL https://rclone.org/install.sh | bash

# Install official Blender 5.2 LTS headless Linux tarball
RUN curl -fsSL "https://download.blender.org/release/Blender${BLENDER_MAJOR}/blender-${BLENDER_VERSION}-linux-x64.tar.xz" \
    -o /tmp/blender.tar.xz \
    && mkdir -p /opt/blender \
    && tar -xf /tmp/blender.tar.xz -C /opt/blender --strip-components=1 \
    && ln -s /opt/blender/blender /usr/local/bin/blender \
    && rm /tmp/blender.tar.xz

WORKDIR /app
COPY cloud/render_job.py /app/render_job.py
COPY cloud/entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

ENTRYPOINT ["/app/entrypoint.sh"]

```


3. Create `.github/workflows/build-image.yml`:
```yaml
name: Build and Push Blender Cloud Worker

on:
  push:
    branches: ["main"]
    paths:
      - "cloud/**"
  workflow_dispatch:

permissions:
  contents: read
  packages: write

jobs:
  build-and-push:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repo
        uses: actions/checkout@v4

      - name: Log in to GitHub Container Registry
        uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Build and push GPU image
        uses: docker/build-push-action@v6
        with:
          context: .
          file: cloud/Dockerfile
          push: true
          tags: ghcr.io/${{ github.repository_owner }}/blender-cloud-worker:latest

```


4. **Link Private GHCR to RunPod:**
* On GitHub: **Settings → Developer Settings → Personal Access Tokens → Tokens (classic)** → generate a token with **`read:packages`** scope only.
* On RunPod: **Settings → Container Registry Auth → Add Credential** → Registry: `ghcr.io`, Username: your GitHub username, Password: the `read:packages` token. Save the **Registry Auth ID** for API calls.



---

## 5. Phase 3 — Core Pipeline Scripts & Scene Standardization

### Step 5.1: Standardize Your First CC0 Landmark & Master Templates

Do this once per landmark in Portable Blender (use Claude Desktop Pro via MCP for fast viewport checks):

1. **Download 1 Safe CC0 Landmark** (e.g., Colosseum or Daytime Eiffel Tower from Sketchfab filtered to **CC0**), **2 Poly Haven CC0 4K `.exr` HDRIs** (`clear_noon_4k.exr`, `golden_hour_4k.exr`), and **2 Freesound CC0 `.wav` SFX**. Log every URL in `licenses/asset_audit_log.csv`.
2. **Normalize the Landmark `.blend`:**
* Join hero meshes into one object named `HERO_LANDMARK`.
* Scale uniformly so total height = **10.0 meters**, bottom sits cleanly at **`Z = 0`**, centered at **`X = 0, Y = 0`**.
* Press `Ctrl + A` → **Apply All Transforms** (Scale must be `1.0, 1.0, 1.0`).
* Duplicate `HERO_LANDMARK`, name it `COLLIDER_PROXY`, simplify geometry (Remesh or Decimate + **Solidify modifier `0.15m**`) so it is 100% watertight, disable it in Render (camera icon OFF), and add **Physics → Fluid → Type: Effector (Collision)**.
* Click **File → External Data → Pack Resources**, then save as `assets/landmarks/colosseum_cc0.blend`.


3. **Create `assets/templates/master_fluid_v1.blend`:**
* Add a `FLUID_DOMAIN` cube (`12m × 12m × 12m`, centered at `Z = 6m`), **Fluid → Domain → Liquid**, Cache Type = **Modular**, Cache Directory = `/workspace/cache_fluid`, Format = **OpenVDB**, Mesh = **ON**.
* Add a `FLUID_INFLOW` sphere (`Z = 11m`), **Fluid → Flow → Liquid → Inflow**.
* Add two cameras aimed at `(0, 0, 4.5)`:
* `CAM_VERTICAL` (for 1080×1920 Shorts/Reels)
* `CAM_HORIZONTAL` (for 3840×2160 16:9 compilations)


* Create 3 procedural PBR materials (zero external textures) with **Fake User (shield icon)** enabled:
* `MAT_CHOCOLATE`: Base Color `#2B140A`, Roughness `0.12`, Coat Weight `0.8`, Subsurface Weight `0.15`.
* `MAT_MUD`: Base Color `#3A2A1D`, Roughness `0.35`, Noise Texture into Bump node.
* `MAT_WATER`: Transmission Weight `1.0`, IOR `1.333`, Roughness `0.02`.




4. **Create `assets/templates/master_balls_v1.blend`:**
* Same `10m` landmark framing + Rigid Body sphere emitter dropping 400–800 glossy gold/glass spheres. *(Bakes 10x faster than fluids; alternate fluid days and ball days to cut cloud GPU costs in half.)*



### Step 5.2: Headless Cloud Render Script (`cloud/render_job.py`)

Save this file in your repo:

```python
import bpy
import os
import sys
import argparse


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--landmark", required=True)
    p.add_argument("--hdri", required=True)
    p.add_argument("--material", default="MAT_CHOCOLATE")
    p.add_argument("--camera", default="CAM_VERTICAL")
    p.add_argument("--res_div", type=int, default=160)
    p.add_argument("--frame_start", type=int, default=1)
    p.add_argument("--frame_end", type=int, default=450)
    p.add_argument("--samples", type=int, default=128)
    p.add_argument("--output", required=True)
    return p.parse_args(argv)


def activate_gpu(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for device_type in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = device_type
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == device_type]
            if gpus:
                for d in prefs.devices:
                    d.use = (d.type == device_type)
                scene.cycles.device = "GPU"
                print(f"[GPU] Activated Cycles {device_type} on {len(gpus)} GPU(s)", flush=True)
                return
        except Exception as exc:
            print(f"[GPU] {device_type} unavailable: {exc}", flush=True)
    raise RuntimeError("No NVIDIA OPTIX/CUDA GPU detected. Aborting to prevent slow CPU billing.")


def append_landmark(blend_path):
    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in ("HERO_LANDMARK", "COLLIDER_PROXY")]
    for obj in data_to.objects:
        if obj is not None:
            bpy.context.collection.objects.link(obj)


def setup_hdri(scene, hdri_path):
    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    out = nt.nodes.new("ShaderNodeOutputWorld")
    env.image = bpy.data.images.load(hdri_path)
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def configure_physics(domain, mat_name, res_div, f_start, f_end):
    mod = domain.modifiers.get("Fluid")
    if not mod:
        return
    ds = mod.domain_settings
    ds.resolution_max = res_div
    ds.cache_type = "MODULAR"
    ds.cache_directory = "/workspace/cache_fluid"
    ds.cache_frame_start = f_start
    ds.cache_frame_end = f_end
    ds.use_mesh = True

    if mat_name == "MAT_CHOCOLATE":
        ds.use_viscosity = True
        ds.viscosity_value = 3.0
    elif mat_name == "MAT_MUD":
        ds.use_viscosity = True
        ds.viscosity_value = 5.5
    else:  # MAT_WATER
        ds.use_viscosity = False
        ds.use_foam_particles = True
        ds.use_spray_particles = True

    mat = bpy.data.materials.get(mat_name)
    if mat:
        domain.data.materials.clear()
        domain.data.materials.append(mat)

    bpy.context.view_layer.objects.active = domain
    print(f"[BAKE] Baking fluid data & mesh (res_div={res_div})...", flush=True)
    bpy.ops.fluid.bake_all()


def main():
    args = parse_args()
    scene = bpy.context.scene
    activate_gpu(scene)
    append_landmark(args.landmark)
    setup_hdri(scene, args.hdri)

    scene.frame_start = args.frame_start
    scene.frame_end = args.frame_end

    domain = bpy.data.objects.get("FLUID_DOMAIN")
    if domain:
        configure_physics(domain, args.material, args.res_div, args.frame_start, args.frame_end)
    else:
        print("[BAKE] Baking rigid-body cache...", flush=True)
        bpy.ops.ptcache.bake_all(bake=True)

    # Render quality & camera setup
    cam = bpy.data.objects.get(args.camera)
    if not cam:
        raise ValueError(f"Camera '{args.camera}' not found in template.")
    scene.camera = cam

    if args.camera == "CAM_HORIZONTAL":
        scene.render.resolution_x, scene.render.resolution_y = 3840, 2160
    else:
        scene.render.resolution_x, scene.render.resolution_y = 1080, 1920

    scene.render.fps = 30
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    scene.cycles.max_bounces = 8
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 8

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    scene.render.filepath = args.output
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"

    print(f"[RENDER] Starting Cycles render -> {args.output}", flush=True)
    bpy.ops.render.render(animation=True)
    print("[RENDER] Completed successfully.", flush=True)


if __name__ == "__main__":
    main()

```

### Step 5.3: Self-Terminating Container Entrypoint (`cloud/entrypoint.sh`)

Uses RunPod's **REST API v2** (`DELETE [https://api.runpod.io/v2/pods/](https://api.runpod.io/v2/pods/){id}`) inside a bash `EXIT` trap so the pod destroys itself whether Blender succeeds, crashes, or hits the 2-hour timeout.

```bash
#!/usr/bin/env bash
set -euo pipefail

mkdir -p /workspace/assets /workspace/out /workspace/cache_fluid

# Configure rclone dynamically from environment variables (zero secrets baked into image)
mkdir -p ~/.config/rclone
cat > ~/.config/rclone/rclone.conf <<EOF
[r2]
type = s3
provider = Cloudflare
access_key_id = ${R2_ACCESS_KEY_ID}
secret_access_key = ${R2_SECRET_ACCESS_KEY}
endpoint = ${R2_ENDPOINT}
acl = private
EOF

JOB_STATUS="failed"

cleanup() {
  echo "[CLEANUP] Uploading logs for ${JOB_ID} (status=${JOB_STATUS})..."
  rclone copyto /workspace/job.log "r2:render-outputs/logs/${JOB_ID}.log" || true

  if [[ -n "${N8N_WEBHOOK_URL:-}" ]]; then
    curl -sS -X POST "${N8N_WEBHOOK_URL}" \
      -H "Content-Type: application/json" \
      -d "{\"job_id\":\"${JOB_ID}\",\"status\":\"${JOB_STATUS}\",\"file\":\"raw/${JOB_ID}.mp4\",\"log\":\"logs/${JOB_ID}.log\"}" || true
  fi

  # Kill-Switch Layer 1: Self-terminate via RunPod REST API v2
  if [[ -n "${RUNPOD_POD_ID:-}" && -n "${RUNPOD_API_KEY:-}" ]]; then
    echo "[CLEANUP] Terminating RunPod Pod ${RUNPOD_POD_ID}..."
    curl -sS --request DELETE \
      --url "https://api.runpod.io/v2/pods/${RUNPOD_POD_ID}" \
      --header "Authorization: Bearer ${RUNPOD_API_KEY}" || true
  fi
}
trap cleanup EXIT

{
  echo "[START] Job=${JOB_ID} Landmark=${LANDMARK_FILE} Material=${MATERIAL_PRESET}"

  # 1. Pull only the tiny assets needed (~100-200 MB, $0 egress)
  rclone copy "r2:landmark-assets/landmarks/${LANDMARK_FILE}" /workspace/assets/
  rclone copy "r2:landmark-assets/templates/${TEMPLATE_FILE}" /workspace/assets/
  rclone copy "r2:landmark-assets/hdris/${HDRI_FILE}" /workspace/assets/

  # 2. Run headless Blender with a strict 2-hour hard timeout
  timeout 7200 blender --background "/workspace/assets/${TEMPLATE_FILE}" \
    --python /app/render_job.py -- \
    --landmark "/workspace/assets/${LANDMARK_FILE}" \
    --hdri "/workspace/assets/${HDRI_FILE}" \
    --material "${MATERIAL_PRESET}" \
    --camera "${CAMERA_NAME:-CAM_VERTICAL}" \
    --res_div "${RES_DIV:-160}" \
    --frame_start "${FRAME_START:-1}" \
    --frame_end "${FRAME_END:-450}" \
    --samples "${SAMPLES:-128}" \
    --output "/workspace/out/${JOB_ID}.mp4"

  # 3. Upload final MP4 to Cloudflare R2
  rclone copyto "/workspace/out/${JOB_ID}.mp4" "r2:render-outputs/raw/${JOB_ID}.mp4"
  JOB_STATUS="done"
  echo "[DONE] Upload complete."
} > /workspace/job.log 2>&1

```

---

## 6. Phase 4 — The 4 Mandatory Pre-Flight & Review Gates

Never upload an unverified landmark or launch an untested cloud job. Run Gates 1–3 locally ($0) for every new landmark, and Gate 4 (~$0.02) once after any Docker/script update.

### Gate 1: License & IP Blacklist Validator (`scripts/precheck_licenses.py`)

Run locally via `py scripts/precheck_licenses.py` before uploading assets to R2:

```python
import csv
import pathlib
import sys

BLACKLIST = [
    "eiffel_night", "louvre_pyramid", "empire_state", "hollywood_sign",
    "sydney_opera", "london_eye", "the_shard", "the_gherkin", "atomium", "neuschwanstein"
]
ALLOWED_LICENSES = {"CC0", "COMMERCIAL", "ODBL"}

audit_rows = {}
with open("licenses/asset_audit_log.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        audit_rows[row["filename"]] = row

errors = []
for folder in ("assets/landmarks", "assets/hdris", "assets/audio_cc0"):
    for path in pathlib.Path(folder).glob("*.*"):
        name_lower = path.name.lower()
        if any(bad in name_lower for bad in BLACKLIST):
            errors.append(f"BLACKLIST HIT: {path.name}")
        meta = audit_rows.get(path.name)
        if not meta:
            errors.append(f"MISSING AUDIT ROW: {path.name}")
        elif meta["license"].strip().upper() not in ALLOWED_LICENSES:
            errors.append(f"INVALID LICENSE ({meta['license']}): {path.name}")

if errors:
    print("GATE 1 FAILED:\n - " + "\n - ".join(errors))
    sys.exit(1)
print("GATE 1 PASSED: All assets verified CC0/Commercial and IP-safe.")

```

### Gate 2: Headless Mesh, Scale & Packing Validator (`scripts/validate_scene.py`)

Run via Portable Blender CLI:

```powershell
& "$HOME\Apps\blender-5.2-lts\blender.exe" --background assets\landmarks\colosseum_cc0.blend --python scripts\validate_scene.py

```

```python
import bpy
import bmesh
import sys

errors = []

hero = bpy.data.objects.get("HERO_LANDMARK")
collider = bpy.data.objects.get("COLLIDER_PROXY")

if not hero:
    errors.append("Missing object: HERO_LANDMARK")
else:
    if any(abs(s - 1.0) > 0.01 for s in hero.scale):
        errors.append(f"HERO_LANDMARK scale not applied: {tuple(hero.scale)}")
    if not (9.5 <= hero.dimensions.z <= 10.5):
        errors.append(f"HERO_LANDMARK height must be ~10.0m, got {hero.dimensions.z:.2f}m")
    min_z = min((hero.matrix_world @ v.co).z for v in hero.data.vertices)
    if abs(min_z) > 0.15:
        errors.append(f"HERO_LANDMARK base not seated at Z=0 (min_z={min_z:.2f}m)")

if not collider:
    errors.append("Missing object: COLLIDER_PROXY")
else:
    if not collider.hide_render:
        errors.append("COLLIDER_PROXY must have hide_render=True")
    bm = bmesh.new()
    bm.from_mesh(collider.data)
    non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
    bm.free()
    if non_manifold > 0:
        errors.append(f"COLLIDER_PROXY has {non_manifold} non-manifold edges (liquid will leak)")

unpacked = [img.name for img in bpy.data.images if img.source == "FILE" and not img.packed_file]
if unpacked:
    errors.append(f"Unpacked external textures (will render pink in cloud): {unpacked}")

if errors:
    print("GATE 2 FAILED:\n - " + "\n - ".join(errors))
    sys.exit(1)
print("GATE 2 PASSED: Landmark scale, watertight collider, and packed textures verified.")

```

### Gate 3: Low-Res Local Playblast & 3-Frame AI Visual QA ($0, ~3 min)

1. In Portable Blender, link `colosseum_cc0.blend` into `master_fluid_v1.blend`.
2. Set Domain Resolution Divisions to **32**, bake in ~20 seconds, and play back the viewport (`Space`) to verify the chocolate/water hits the monument cleanly without flying off-camera.
3. Render **3 single Cycles CPU frames** (Frame 15, Frame 180, Frame 400) at **16 samples + OpenImageDenoise**.
4. Drop all 3 PNGs into **Claude Desktop Pro** with this check prompt:
> *"Audit these 3 stills for a viral 9:16 social Short: (1) Is the landmark instantly recognizable in Frame 1? (2) Does the liquid read clearly as glossy chocolate/mud/water without dark mush or blown highlights? (3) Any floating mesh artifacts or awkward framing? Give exact parameter fixes if anything fails."*



### Gate 4: Cloud OptiX & Triple-Kill-Switch Smoke Test (~$0.02, 3 min)

RunPod REST API v2 supports **native Pod lifecycle controls** (`restarts.terminateOnExit: true` + `stopAt` RFC 3339 timestamp lease). Combined with your container's `trap cleanup EXIT`, you get **3 independent kill-switches**.

Run this Python test script (`scripts/smoke_test_runpod.py`) from Antigravity Pro (requires `RUNPOD_API_KEY`, R2 keys, and your GHCR Registry Auth ID set as Windows user environment variables):

```python
import os
import datetime
import requests

# Calculate hard stopAt lease = 2 hours from now in RFC 3339 UTC
stop_at = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ")

payload = {
    "name": "smoke-test-10frames",
    "image": "ghcr.io/YOUR_GITHUB_USERNAME/blender-cloud-worker:latest",
    "cloud": "COMMUNITY",
    "gpu": {"id": "NVIDIA GeForce RTX 3090", "count": 1},
    "disk": 25,
    "stopAt": stop_at,
    "restarts": {
        "policy": "NEVER",
        "terminateOnExit": True
    },
    "env": {
        "JOB_ID": "smoke_001",
        "LANDMARK_FILE": "colosseum_cc0.blend",
        "TEMPLATE_FILE": "master_fluid_v1.blend",
        "HDRI_FILE": "golden_hour_4k.exr",
        "MATERIAL_PRESET": "MAT_CHOCOLATE",
        "CAMERA_NAME": "CAM_VERTICAL",
        "RES_DIV": "32",
        "FRAME_START": "1",
        "FRAME_END": "10",
        "SAMPLES": "32",
        "R2_ACCESS_KEY_ID": os.environ["R2_ACCESS_KEY_ID"],
        "R2_SECRET_ACCESS_KEY": os.environ["R2_SECRET_ACCESS_KEY"],
        "R2_ENDPOINT": os.environ["R2_ENDPOINT"],
        "RUNPOD_API_KEY": os.environ["RUNPOD_API_KEY"],
    },
}

resp = requests.post(
    "https://api.runpod.io/v2/pods",
    headers={
        "Authorization": f"Bearer {os.environ['RUNPOD_API_KEY']}",
        "Content-Type": "application/json",
    },
    json=payload,
    timeout=30,
)
print(resp.status_code, resp.text)

```

**Pass Criteria (Check All 4):**

1. Open `r2:render-outputs/logs/smoke_001.log` → confirms **`[GPU] Activated Cycles OPTIX on 1 GPU(s)`**.
2. `r2:render-outputs/raw/smoke_001.mp4` plays cleanly (10 frames).
3. Pod disappears automatically from your RunPod Console within 60 seconds of finishing.
4. **Forced-Crash Test:** Re-run with `"LANDMARK_FILE": "DOES_NOT_EXIST.blend"` and confirm the pod still logs the error to R2 and **auto-terminates** within 60 seconds.

---

## 7. Phase 5 — Automation, Audio & Publishing Stack (n8n + APIs)

Once Gates 1–4 pass and your first manually triggered full Short looks strong, connect the 24/7 automation layer.

### Step 7.1: Deploy Self-Hosted n8n + FFmpeg on Your VPS

Provision an **Oracle Cloud Always Free Ubuntu ARM VM** ($0) or **$4–$6/mo Hetzner/DigitalOcean Ubuntu VPS**, install Docker + Docker Compose + FFmpeg, point your domain A-record (`n8n.yourdomain.com`) to the VPS IP, and open **only ports 80 and 443** in the firewall (block port `5678` externally).

Create `/opt/n8n/docker-compose.yml` (using Caddy for automatic HTTPS SSL certificates):

```yaml
services:
  caddy:
    image: caddy:2-alpine
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy_data:/data
    depends_on:
      - n8n

  n8n:
    image: docker.n8n.io/n8nio/n8n:latest
    restart: unless-stopped
    environment:
      - N8N_HOST=n8n.yourdomain.com
      - N8N_PROTOCOL=https
      - WEBHOOK_URL=https://n8n.yourdomain.com/
      - N8N_WEBHOOK_URL=https://n8n.yourdomain.com/
      - N8N_PROXY_HOPS=1
      - GENERIC_TIMEZONE=Asia/Kolkata
      - TZ=Asia/Kolkata
      - N8N_ENCRYPTION_KEY=REPLACE_WITH_32_CHAR_RANDOM_STRING
    volumes:
      - n8n_data:/home/node/.n8n
      - ./shared:/data/shared

volumes:
  caddy_data:
  n8n_data:

```

Create `/opt/n8n/Caddyfile`:

```text
n8n.yourdomain.com {
    reverse_proxy n8n:5678
}

```

Start with `docker compose up -d` and save a backup copy of `N8N_ENCRYPTION_KEY` in your password manager (losing it makes stored credentials unrecoverable).

### Step 7.2: Connect Publishing & Review APIs

1. **Telegram HITL Bot:** Message `@BotFather` on Telegram → `/newbot` → copy the Bot Token and your personal numeric Chat ID into n8n's Telegram credential.
2. **YouTube Data API v3:**
* Create a Google Cloud Project → enable **YouTube Data API v3** → create OAuth 2.0 Web Client credentials with redirect URI `[https://n8n.yourdomain.com/rest/oauth2-credential/callback](https://n8n.yourdomain.com/rest/oauth2-credential/callback)`.
* **2026 API Quota & Compliance Notes:**
* Default free quota allows **100 `videos.insert` uploads/day** (each upload costs 1 unit from its own dedicated bucket).
* Unverified Google Cloud projects upload API videos as **Private** until you pass the free YouTube API Services Audit. During your first 30 days, either toggle approved videos from Private → Public in 5 seconds inside YouTube Studio, or submit the YouTube API audit form once your channel has 15+ videos.
* In every `videos.insert` request, explicitly include `"selfDeclaredMadeForKids": false` and (for non-sponsored videos) `"paidProductPlacementDetails": {"hasPaidProductPlacement": false}` per YouTube's November 2026 API rules.




3. **Instagram Graph API:**
* Switch your Instagram account to **Creator/Professional**, link it to a Facebook Page, create a Meta Developer App with `instagram_content_publish` permission, and connect via n8n's Facebook Graph API node.



### Step 7.3: Build the 3 n8n Workflows

1. **Workflow A — Daily Render Dispatcher (Schedule: 02:00 IST):**
* **Node 1 (Schedule Trigger):** Fires daily at 2:00 AM IST.
* **Node 2 (Queue Picker):** Reads next `status = pending` row from a Google Sheet or SQLite table (`landmark`, `template`, `material`, `hdri`, `camera`, `sfx_file`). Enforces rotation so consecutive days never repeat the same landmark + material.
* **Node 3 (HTTP Request → RunPod API v2):** Calls `POST [https://api.runpod.io/v2/pods](https://api.runpod.io/v2/pods)` with `terminateOnExit: true`, `stopAt = Now + 2 hours`, and `N8N_WEBHOOK_URL` pointing to Workflow B.


2. **Workflow B — Audio Mux, Telegram Approval & Auto-Publish:**
* **Node 1 (Webhook Trigger):** Receives `{job_id, status, file}` from `entrypoint.sh`. If `status == "failed"`, sends the R2 log link to Telegram and stops.
* **Node 2 (Audio Track):** Pulls matching CC0 `.wav` from R2 (Option A, $0) OR calls `POST [https://api.elevenlabs.io/v1/sound-generation](https://api.elevenlabs.io/v1/sound-generation)` on your Starter plan (Option B, 200 credits/clip).
* **Node 3 (FFmpeg Audio Mux):** Merges video + audio with broadcast loudness normalization:
```bash
ffmpeg -y -i raw.mp4 -i sfx.wav -c:v copy -c:a aac -b:a 192k \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" -shortest final_short.mp4

```


* **Node 4 (Telegram Approval Gate — Wait for Webhook):** Sends `final_short.mp4` to your phone with inline buttons **`[Approve & Publish]`** and **`[Reject]`**.
* **Node 5 (Publish Branch):** On Approve, uploads to **YouTube Shorts** (`#Shorts` + titles/tags) and **Instagram Reels**, marks row `published`, and archives the clip key for Workflow C.


3. **Workflow C — Bi-Weekly 4K Compilation Builder:**
* **Trigger:** Every 14 days (or once 16 approved 16:9 clips accumulate).
* **FFmpeg Stitcher:** Concatenates 16 clips with 0.5-second crossfades (`xfade`) into an **8-to-10 minute long-form 4K video** to unlock YouTube mid-roll AdSense revenue, then notifies you on Telegram for final publish approval.



---

## 8. 7-Day Launch & Execution Checklist

1. **Day 1 — Local Portable Setup ($0):** Create workspace folders, extract Portable Blender 5.2 LTS, install `mcp-for-blender` (version 2.5.0+ with `BLENDER_MCP_SAFE_MODE=1`), connect Claude Desktop Pro & Antigravity Pro.
2. **Day 2 — First CC0 Asset Prep ($0):** Source 1 safe CC0 landmark + 2 Poly Haven HDRIs + 2 Freesound CC0 SFX. Log all URLs in `asset_audit_log.csv`. Build `master_fluid_v1.blend` and normalize the landmark to 10m height + watertight `COLLIDER_PROXY`.
3. **Day 3 — Local Pre-Flight Gates 1–3 ($0):** Run `precheck_licenses.py`, `validate_scene.py`, a 32-res Workbench playblast, and 3-frame Cycles visual QA in Claude Desktop Pro until lighting and framing look crisp.
4. **Day 4 — Cloud Infrastructure & Gate 4 (~$0.05):** Configure Cloudflare R2 (with 30-day lifecycle rule), load $10 prepaid credit on RunPod (no auto-reload), push `Dockerfile` + GitHub Actions to build `ghcr.io`, link GHCR to RunPod, and pass both the 10-frame OptiX smoke test and forced-crash kill-switch test.
5. **Day 5 — First Full Cloud Renders (~$0.50):** Render 2 complete 15-second clips (1 Chocolate fluid, 1 Gold Balls rigid-body) on RunPod RTX 3090 Community Cloud. Measure exact render minutes and actual cost per video.
6. **Day 6 — Automation Server Setup ($0–$6):** Deploy self-hosted n8n + Caddy + FFmpeg on Oracle Always Free or VPS, connect Telegram approval bot, YouTube Data API v3, and Instagram Graph API.
7. **Day 7 — Scale Asset Library & Go Live:** Prep 4 more whitelisted CC0 landmarks (e.g., Taj Mahal, Pyramids, Leaning Tower of Pisa, Daytime Eiffel Tower) through Gates 1–3, upload to R2, load 30 rotated combinations into your n8n queue, and turn on Workflow A.