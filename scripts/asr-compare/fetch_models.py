"""Download onnx-asr int8 models into the Hugging Face cache (set HF_HOME to <work>/hf)."""
import onnx_asr, sys, time
for name in sys.argv[1:]:
    t=time.time()
    try:
        m = onnx_asr.load_model(name, quantization="int8")
        print(name, "ok", round(time.time()-t,1), flush=True)
    except Exception as e:
        print(name, "FAIL", repr(e)[:300], flush=True)
