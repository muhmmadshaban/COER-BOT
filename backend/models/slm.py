from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
from config import SLM_MODEL_NAME

class SmallLanguageModel:
    def __init__(self, model_name: str = SLM_MODEL_NAME):
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.pipeline = None
        self._load_model()
    
    def _load_model(self):
        """Load the small language model"""
        print(f"Loading model: {self.model_name}")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=torch.float16,
            device_map="auto",
            load_in_8bit=True  # Use 8-bit quantization to save memory
        )
        
        self.pipeline = pipeline(
            "text-generation",
            model=self.model,
            tokenizer=self.tokenizer,
            torch_dtype=torch.float16,
            device_map="auto"
        )
    
    def generate(self, prompt: str, max_length: int = 512, temperature: float = 0.7) -> str:
        """Generate text based on prompt"""
        messages = [
            {"role": "system", "content": "You are a helpful assistant that answers questions based on the provided context."},
            {"role": "user", "content": prompt}
        ]
        
        # Format for Phi-3 model
        formatted_prompt = self.tokenizer.apply_chat_template(
            messages, 
            tokenize=False, 
            add_generation_prompt=True
        )
        
        outputs = self.pipeline(
            formatted_prompt,
            max_new_tokens=max_length,
            do_sample=True,
            temperature=temperature,
            eos_token_id=self.tokenizer.eos_token_id,
            pad_token_id=self.tokenizer.eos_token_id
        )
        
        # Extract the generated text
        generated_text = outputs[0]["generated_text"]
        response = generated_text[len(formatted_prompt):].strip()
        
        # Clean up response
        if response.startswith("Answer:"):
            response = response[7:].strip()
        
        return response

# Example usage
if __name__ == "__main__":
    slm = SmallLanguageModel()
    response = slm.generate("What is machine learning?")
    print(response)