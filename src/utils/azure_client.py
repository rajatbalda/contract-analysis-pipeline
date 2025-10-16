"""
Azure OpenAI client wrapper
"""

import os
import logging
from typing import List, Dict, Any, Optional
from openai import AzureOpenAI
from openai import OpenAIError


class AzureOpenAIClient:
    """
    Standardized Azure OpenAI client wrapper
    """
    
    def __init__(self):
        self.logger = logging.getLogger("azure_client")
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self) -> None:
        """Initialize the Azure OpenAI client"""
        try:
            self.client = AzureOpenAI(
                api_key=os.getenv("AZURE_OPENAI_API_KEY"),
                api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview"),
                azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
            )
            self.logger.info("Azure OpenAI client initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize Azure OpenAI client: {str(e)}")
            raise
    
    async def create_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Create a chat completion
        
        Args:
            messages: List of message dictionaries
            model: Model to use (defaults to env variable)
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            **kwargs: Additional parameters
            
        Returns:
            Completion response
        """
        try:
            if not self.client:
                raise Exception("Azure OpenAI client not initialized")
            
            model_name = model or os.getenv("AZURE_OPENAI_MODEL", "gpt-4o-mini")
            
            response = self.client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )
            
            return {
                "content": response.choices[0].message.content,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                },
                "model": model_name,
                "finish_reason": response.choices[0].finish_reason
            }
            
        except OpenAIError as e:
            self.logger.error(f"Azure OpenAI API error: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error in create_completion: {str(e)}")
            raise
    
    async def create_embedding(
        self,
        text: str,
        model: str = "text-embedding-ada-002"
    ) -> List[float]:
        """
        Create embeddings for text
        
        Args:
            text: Text to embed
            model: Embedding model to use
            
        Returns:
            Embedding vector
        """
        try:
            if not self.client:
                raise Exception("Azure OpenAI client not initialized")
            
            response = self.client.embeddings.create(
                model=model,
                input=text
            )
            
            return response.data[0].embedding
            
        except OpenAIError as e:
            self.logger.error(f"Azure OpenAI embedding error: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error in create_embedding: {str(e)}")
            raise
    
    def is_available(self) -> bool:
        """Check if the client is available and configured"""
        return self.client is not None and all([
            os.getenv("AZURE_OPENAI_API_KEY"),
            os.getenv("AZURE_OPENAI_ENDPOINT"),
            os.getenv("AZURE_OPENAI_MODEL")
        ])
