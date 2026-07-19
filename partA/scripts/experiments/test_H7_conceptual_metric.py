import sys
import unicodedata
import tiktoken
from transformers import AutoTokenizer

sys.stdout.reconfigure(encoding='utf-8')

corpora = {
    "eng": "partA/corpus/eng_Latn.txt",
    "hin": "partA/corpus/hin_Deva.txt",
    "kan": "partA/corpus/kan_Knda.txt",
    "tam": "partA/corpus/tam_Taml.txt",
}

print("Loading tokenizers...")
enc_gpt2 = tiktoken.get_encoding("gpt2")

tok_xlm = AutoTokenizer.from_pretrained("xlm-roberta-base")
encode_xlm = lambda s: tok_xlm.encode(s, add_special_tokens=False)

def evaluate_tokenizer(tok_name, encode_fn):
    print(f"\n=== TOKENIZER: {tok_name} ===")
    print(f"{'Lang':<8}{'Sentences':<12}{'Words':<12}{'Tokens':<12}{'Tok/Sent':<15}{'Tok/Word (Fert)':<18}{'Tok/Char':<12}{'Sent Ratio vs Eng':<20}")
    print("-" * 105)
    
    eng_tok_per_sent = 0
    
    for lang, path in corpora.items():
        total_sents = 0
        total_words = 0
        total_chars = 0
        total_tokens = 0
        
        with open(path, "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line:
                    continue
                line = unicodedata.normalize("NFC", line).lower()
                tokens = encode_fn(line)
                words = line.split()  # collapsed whitespace
                chars = len(line)
                
                total_sents += 1
                total_words += len(words)
                total_chars += chars
                total_tokens += len(tokens)
                
        tok_per_sent = total_tokens / total_sents
        fertility = total_tokens / total_words
        tok_per_char = total_tokens / total_chars
        
        if lang == "eng":
            eng_tok_per_sent = tok_per_sent
            ratio_str = "1.00x (base)"
        else:
            ratio = tok_per_sent / eng_tok_per_sent
            ratio_str = f"{ratio:.2f}x"
            
        print(f"{lang:<8}{total_sents:<12}{total_words:<12}{total_tokens:<12}{tok_per_sent:<15.2f}{fertility:<18.2f}{tok_per_char:<12.3f}{ratio_str:<20}")

evaluate_tokenizer("gpt2", enc_gpt2.encode)
evaluate_tokenizer("hf:xlm-roberta-base", encode_xlm)
