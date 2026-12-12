#!/usr/bin/env bash
set -euo pipefail

mkdir -p /workspace/assets /workspace/out /workspace/cache_fluid
touch /workspace/job.log
cp /usr/bin/rclone /tmp/rclone && chmod +x /tmp/rclone
RCLONE_BIN="/tmp/rclone"

JOB_ID="${JOB_ID:-job_$(date -u +%Y%m%dT%H%M%SZ)}"
MATERIAL_PRESET="${MATERIAL_PRESET:-MAT_CHOCOLATE}"
CAMERA_NAME="${CAMERA_NAME:-CAM_VERTICAL}"
RES_DIV="${RES_DIV:-160}"
FRAME_START="${FRAME_START:-1}"
FRAME_END="${FRAME_END:-450}"
SAMPLES="${SAMPLES:-128}"

JOB_STATUS="failed"
OUTPUT_KEY=""
TAIL_PID=""

# Stream /workspace/job.log to container stdout so RunPod Web Console shows live progress,
# while keeping main execution in the parent shell so JOB_STATUS updates propagate to cleanup().
tail -n +1 -f /workspace/job.log &
TAIL_PID=$!

cleanup() {
  set +e
  local safe_job_id="${JOB_ID:-unknown_job}"
  safe_job_id="${safe_job_id//\"/}"
  local status="${JOB_STATUS:-failed}"
  local log_key="logs/${safe_job_id}.log"

  echo "[CLEANUP] Uploading logs for ${safe_job_id} (status=${status})..." >> /workspace/job.log
  sleep 0.2
  if [[ -n "${TAIL_PID:-}" ]]; then
    kill "${TAIL_PID}" 2>/dev/null || true
    wait "${TAIL_PID}" 2>/dev/null || true
  fi

  if [[ -f ~/.config/rclone/rclone.conf && -f /workspace/job.log ]]; then
    rclone copyto /workspace/job.log "r2:render-outputs/${log_key}" || echo "[CLEANUP] WARNING: Failed to upload job.log to R2."
  fi

  if [[ -n "${N8N_WEBHOOK_URL:-}" ]]; then
    curl -sS --retry 2 --retry-delay 2 -X POST "${N8N_WEBHOOK_URL}" \
      -H "Content-Type: application/json" \
      -d "{\"job_id\":\"${safe_job_id}\",\"status\":\"${status}\",\"file\":\"${OUTPUT_KEY:-}\",\"log\":\"${log_key}\"}" || true
  fi

  # Kill-Switch Layer 1: Self-terminate via RunPod REST API v2
  if [[ -n "${RUNPOD_POD_ID:-}" && -n "${RUNPOD_API_KEY:-}" ]]; then
    echo "[CLEANUP] Terminating RunPod Pod ${RUNPOD_POD_ID}..."
    curl -sS --retry 3 --retry-delay 2 \
      -w "\n[CLEANUP] RunPod DELETE HTTP %{http_code}\n" \
      --request DELETE \
      --url "https://api.runpod.io/v2/pods/${RUNPOD_POD_ID}" \
      --header "Authorization: Bearer ${RUNPOD_API_KEY}" || true
  fi
}
trap cleanup EXIT

{
  if [[ ! "${JOB_ID}" =~ ^[A-Za-z0-9._-]+$ ]]; then
    echo "[ERROR] Invalid JOB_ID '${JOB_ID}'. Use only letters, numbers, '.', '_', '-'."
    exit 1
  fi

  for var_name in R2_ACCESS_KEY_ID R2_SECRET_ACCESS_KEY R2_ENDPOINT LANDMARK_FILE TEMPLATE_FILE HDRI_FILE; do
    if [[ -z "${!var_name:-}" ]]; then
      echo "[ERROR] Missing required environment variable: ${var_name}"
      exit 1
    fi
  done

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
no_check_bucket = true
EOF

  LANDMARK_LOCAL="/workspace/assets/$(basename "${LANDMARK_FILE}")"
  TEMPLATE_LOCAL="/workspace/assets/$(basename "${TEMPLATE_FILE}")"
  HDRI_LOCAL="/workspace/assets/$(basename "${HDRI_FILE}")"
  OUTPUT_LOCAL="/workspace/out/${JOB_ID}.mp4"

  echo "[START] Job=${JOB_ID} Landmark=${LANDMARK_FILE} Template=${TEMPLATE_FILE} Material=${MATERIAL_PRESET}"

  # 1. Pull only the tiny assets needed (~100-200 MB, $0 egress)
  "${RCLONE_BIN}" copyto "r2:landmark-assets/landmarks/${LANDMARK_FILE}" "${LANDMARK_LOCAL}"
  "${RCLONE_BIN}" copyto "r2:landmark-assets/templates/${TEMPLATE_FILE}" "${TEMPLATE_LOCAL}"
  "${RCLONE_BIN}" copyto "r2:landmark-assets/hdris/${HDRI_FILE}" "${HDRI_LOCAL}"

  for f in "${LANDMARK_LOCAL}" "${TEMPLATE_LOCAL}" "${HDRI_LOCAL}"; do
    if [[ ! -s "${f}" ]]; then
      echo "[ERROR] Expected asset missing or empty after download: ${f}"
      exit 1
    fi
  done

  # 2. Run headless Blender with a strict 2-hour hard timeout (+30s SIGKILL grace)
  set +e
  timeout --kill-after=30 7200 blender --background "${TEMPLATE_LOCAL}" \
    --python-exit-code 1 \
    --python /app/render_job.py -- \
    --landmark "${LANDMARK_LOCAL}" \
    --hdri "${HDRI_LOCAL}" \
    --material "${MATERIAL_PRESET}" \
    --camera "${CAMERA_NAME}" \
    --res_div "${RES_DIV}" \
    --frame_start "${FRAME_START}" \
    --frame_end "${FRAME_END}" \
    --samples "${SAMPLES}" \
    --output "${OUTPUT_LOCAL}"
  BLENDER_EXIT=$?
  set -e

  if [[ ${BLENDER_EXIT} -eq 124 || ${BLENDER_EXIT} -eq 137 ]]; then
    echo "[ERROR] Blender exceeded 2-hour timeout (exit=${BLENDER_EXIT})."
    exit "${BLENDER_EXIT}"
  elif [[ ${BLENDER_EXIT} -ne 0 ]]; then
    echo "[ERROR] Blender failed with exit code ${BLENDER_EXIT}."
    exit "${BLENDER_EXIT}"
  fi

  if [[ ! -s "${OUTPUT_LOCAL}" ]]; then
    echo "[ERROR] Expected rendered video missing or empty: ${OUTPUT_LOCAL}"
    exit 1
  fi

  # 3. Upload final MP4 to Cloudflare R2
  rclone copyto "${OUTPUT_LOCAL}" "r2:render-outputs/raw/${JOB_ID}.mp4"
  OUTPUT_KEY="raw/${JOB_ID}.mp4"
  JOB_STATUS="done"
  echo "[DONE] Upload complete -> ${OUTPUT_KEY}."
} >> /workspace/job.log 2>&1
