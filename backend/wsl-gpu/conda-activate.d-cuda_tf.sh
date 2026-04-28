#!/usr/bin/env bash
# Source from conda env: etc/conda/activate.d/ (see README Windows WSL section).
# Ensures pip-installed nvidia-cu12 libs are on LD_LIBRARY_PATH for TensorFlow GPU.
_SITE="$(python -c "import site; print(site.getsitepackages()[0])" 2>/dev/null)"
if [[ -n "${_SITE}" && -d "${_SITE}/nvidia" ]]; then
  _CUDA_LIBS="$(find "${_SITE}/nvidia" -type d -name lib 2>/dev/null | paste -sd:)"
  if [[ -n "${_CUDA_LIBS}" ]]; then
    export LD_LIBRARY_PATH="${_CUDA_LIBS}${LD_LIBRARY_PATH:+:${LD_LIBRARY_PATH}}"
  fi
fi
unset _SITE _CUDA_LIBS
