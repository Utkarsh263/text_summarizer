from transformers import T5Tokenizer

# Load original tokenizer
tokenizer = T5Tokenizer.from_pretrained("t5-small")

# Save missing files into your folder
tokenizer.save_pretrained("./saved_summary_model")