import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, AutoConfig
import os

from huggingface_hub import login
# Login to Hugging Face Hub if token exists, skip if not
try:
	HF_TOKEN = os.environ.get("HUGGINGFACE_TOKEN", "").strip()
	if HF_TOKEN:
		login(token=HF_TOKEN)
except Exception:
	# Skip login errors to run with public models
	pass

system_prompt = "You are a helpful and honest English-speaking assistant. Please always answer in the most helpful way possible while maintaining safety.\n"
system_prompt += "Your responses should not contain any harmful, racist, sexist, toxic, dangerous, or illegal content. Please ensure your responses are free from social bias and are positive."
system_prompt += "If a question doesn't make sense or isn't reasonable in terms of information, explain why instead of answering something inaccurate. If you don't know the answer to a question, say you don't know and please don't share misleading information."


class VistralChatbot:
    def __init__(self, prompt=system_prompt):
        """Hàm gọi chatbot của Việt Nam.
        Call: có lưu lịch sự cuộc hội thoại, truyền nhiều lần. Làm mới bằng cách để param reset=True

        Args:
            prompt (str): Chỉnh phong cách chatbot
        >>> VistralChatbot("Bạn là một trợ lí Tiếng Việt nhiệt tình và trung thực.")
        """
        
        # Dummy mode for fast operation on weak machines
        self.dummy_mode = os.environ.get("DUMMY_MODE", "").strip() in ("1", "true", "True")
        if not self.dummy_mode:
            # Load tokenizer and model
            self.tokenizer = AutoTokenizer.from_pretrained('Viet-Mistral/Vistral-7B-Chat')
            self.model = AutoModelForCausalLM.from_pretrained(
				'Viet-Mistral/Vistral-7B-Chat',
				torch_dtype=torch.bfloat16, # change to torch.float16 if you're using V100
				device_map="auto",
				use_cache=True,
			)
        
        self.prompt = prompt # Pass initial prompt to customize chatbot style
        
        # Set initial conversation
        self.conversation = [{"role": "system", "content": self.prompt }]
        
    def call(self, human, prompt, reset=True, specific = False, add = False):
        """Interact with chatbot

        Args:
            human (string): Conversation text.
            reset (bool, optional): Reset conversation. Defaults to False.
            prompt (string): Customize chatbot style.
        >>> Call("Hello, who are you?")
        I am a helpful AI assistant.
        """
        
        # Reset conversation
        if reset:
            self.prompt = prompt
            self.conversation = [{"role": "system", "content": self.prompt }]
            print("The chat history has been cleared!")
        
        if add:
            self.conversation.extend(add)
        
        # Add user conversation
        self.conversation.append({"role": "user", "content": human })
        
        # Set parameters
        if getattr(self, "dummy_mode", False):
            assistant = "Thank you for sharing. I have noted your response and will ask the next question."
        else:
            if specific:
                input_ids = self.tokenizer.apply_chat_template(self.conversation, return_tensors="pt").to(self.model.device)
                out_ids = self.model.generate(
                    input_ids=input_ids,
                    max_new_tokens=768,
                    do_sample=True,
                    top_p=0.1,
                    top_k=2,
                    temperature=0.1
                )
            else:
                input_ids = self.tokenizer.apply_chat_template(self.conversation, return_tensors="pt").to(self.model.device)
                
                out_ids = self.model.generate(
                    input_ids=input_ids,
                    max_new_tokens=768,
                    do_sample=True,
                    top_p=0.6,
                    top_k=30,
                    temperature=0.2,
                    repetition_penalty=1.05,
                )
            assistant = self.tokenizer.batch_decode(out_ids[:, input_ids.size(1): ], skip_special_tokens=True)[0].strip()
        # Add chatbot conversation
        self.conversation.append({"role": "assistant", "content": assistant })
        return assistant
    

class PhoGPTChatbot:
    def __init__(self):
        """Hàm gọi chatbot của Việt Nam.
        Call: có lưu lịch sự cuộc hội thoại, truyền nhiều lần. Làm mới bằng cách để param reset=True

        >>> PhoGPTChatbot("Bạn là một trợ lí Tiếng Việt nhiệt tình và trung thực.")
        """
        
        model_path = "vinai/PhoGPT-4B-Chat"  

        config = AutoConfig.from_pretrained(model_path, trust_remote_code=True)  
        config.init_device = "cuda"
        # config.attn_config['attn_impl'] = 'flash' # If installed: this will use either Flash Attention V1 or V2 depending on what is installed

        self.model = AutoModelForCausalLM.from_pretrained(
            model_path, 
            config=config, 
            torch_dtype=torch.bfloat16, 
            trust_remote_code=True,
            cache_dir ="/workspace/ai_intern/Shine/pretrained_weights"
            )
        # If your GPU does not support bfloat16:
        # model = AutoModelForCausalLM.from_pretrained(model_path, config=config, torch_dtype=torch.float16, trust_remote_code=True)
        self.model.eval()  

        self.tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)  

        PROMPT_TEMPLATE = "### Câu hỏi: {instruction}\n### Trả lời:"  
        
    def call(self, human, prompt, reset=True, specific = False, add = False):
        """Tương tác với chatbot

        Args:
            human (string): Câu hội thoại.
            reset (bool, optional): Làm mới cuộc hội thoại. Defaults to False.
            prompt (string): Chỉnh phong cách chatbot.
        >>> Call("Xin chào, bạn là ai?")
        Tôi là Nhị đẹp trai, tốt bụng, luôn quan tâm và giúp đỡ người khác.
        """
        
        # Làm mới cuộc hội thoại
        if reset:
            self.prompt = prompt
            self.conversation = [{"role": "system", "content": self.prompt }]
            print("The chat history has been cleared!")
        
        # Truyền cuộc hội thoại của người vào
        self.conversation.append({"role": "user", "content": human })
        
        # Chỉnh thông số
        
        if specific:
            if add:
                self.conversation.extend(add)
            input_prompt = self.tokenizer.apply_chat_template(self.conversation, return_tensors="pt", tokenize=False, add_generation_prompt=True)
            input_ids = self.tokenizer(input_prompt, return_tensors="pt")  
            out_ids = self.model.generate(
                inputs=input_ids["input_ids"].to("cuda"),  
                attention_mask=input_ids["attention_mask"].to("cuda"),  
                max_new_tokens=768,
                do_sample=True,
                top_p=0.1,
                top_k=2,
                temperature=0.1,
                eos_token_id=self.tokenizer.eos_token_id,  
                pad_token_id=self.tokenizer.pad_token_id  
            )
        else:
            input_prompt = self.tokenizer.apply_chat_template(self.conversation, return_tensors="pt", tokenize=False, add_generation_prompt=True)
            input_ids = self.tokenizer(input_prompt, return_tensors="pt")  
            out_ids = self.model.generate(
                inputs=input_ids["input_ids"].to("cuda"),  
                attention_mask=input_ids["attention_mask"].to("cuda"),  
                max_new_tokens=768,
                do_sample=True,
                top_p=0.9,
                top_k=30,
                temperature=1,
                repetition_penalty=1.05,
                eos_token_id=self.tokenizer.eos_token_id,  
                pad_token_id=self.tokenizer.pad_token_id  
            )
        response = self.tokenizer.batch_decode(out_ids, skip_special_tokens=True)[0]  
        response = response.split("### Trả lời:")[1]

        return response
