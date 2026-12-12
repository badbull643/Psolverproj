"""Local V51 Qwen loader retained verbatim. No network requests."""
from pathlib import Path
import os,json,hashlib
from engine import require
WEIGHT='2bada8a7450677000f678be90653b85d364de7db25eb5ea54136ada5f3933730'
def locate(path):
 if path:return Path(path).expanduser()
 if os.getenv('QWEN_GGUF'):return Path(os.environ['QWEN_GGUF'])
 b=Path(os.getenv('OLLAMA_MODELS') or Path.home()/'.ollama'/'models')
 m=b/'manifests'/'registry.ollama.ai'/'library'/'qwen2.5'/'7b'
 require(m.is_file(),'No original qwen2.5:7b manifest. Set QWEN_GGUF to the existing model file.')
 d=next(x['digest'] for x in json.loads(m.read_text())['layers'] if x['mediaType']=='application/vnd.ollama.image.model')
 return b/'blobs'/d.replace(':','-')
def filehash(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(2**22),b''):h.update(x)
 return h.hexdigest()
def get_model(a,p):
 path=locate(a.model)
 print('Checking local model bytes ...',flush=True)
 require(filehash(path)==WEIGHT,'Different weights. Original V7 model required. No inference started.')
 import llama_cpp as lib
 require(lib.__version__==p['backend'],'Use the original llama-cpp-python 0.3.4 environment.')
 if a.gpu and hasattr(lib,'llama_supports_gpu_offload'):require(lib.llama_supports_gpu_offload(),'GPU unavailable. Use --gpu 0 in a separate folder for CPU.')
 class Meter(lib.Llama):
  forward=0
  def eval(self,tokens):
   result=super().eval(tokens);self.forward+=len(tokens);return result
 model=Meter(model_path=str(path),n_ctx=p['context'],n_batch=p['batch'],n_gpu_layers=a.gpu,verbose=False)
 require([model.tokenize(str(i).encode(),add_bos=False,special=False) for i in range(8)]==[[i] for i in range(15,23)],'V7 digit IDs differ')
 for token in [b'<|im_start|>',b'<|im_end|>']:
  require(len(model.tokenize(token,add_bos=False,special=True))==1,'Chat delimiter unavailable')
 return model,lib
def tokenize(m,s):return m.tokenize(s.encode('utf8'),add_bos=False,special=True)
