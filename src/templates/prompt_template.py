"""
Prompt Template System

Systematic prompt engineering and optimization.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import json
from .jinja2_engine import Jinja2TemplateEngine, RenderResult


@dataclass
class PromptTemplate:
    """Structured prompt template with Jinja2 support"""
    name: str
    description: str
    template: str
    variables: List[str]
    examples: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    use_jinja2: bool = False  # Enable Jinja2 rendering
    
    def __post_init__(self):
        """Initialize Jinja2 engine if enabled"""
        if self.use_jinja2:
            self._jinja2_engine = Jinja2TemplateEngine()
    
    def format(self, **kwargs) -> str:
        """Format template with variables"""
        if self.use_jinja2:
            result = self._jinja2_engine.render(
                self.template, 
                kwargs,
                cache_key=self.name
            )
            if not result.success:
                raise ValueError(f"Template rendering failed: {result.error}")
            return result.output
        else:
            # Legacy string format
            return self.template.format(**kwargs)
    
    def render(self, **kwargs) -> RenderResult:
        """
        Render template with Jinja2 and get detailed result.
        
        Returns:
            RenderResult with timing and metadata
        """
        if not self.use_jinja2:
            raise ValueError("Jinja2 rendering not enabled for this template. Set use_jinja2=True")
        
        return self._jinja2_engine.render(
            self.template,
            kwargs,
            cache_key=self.name
        )
    
    def validate(self, **kwargs) -> bool:
        """Validate that all required variables are provided"""
        return all(var in kwargs for var in self.variables)


class MicroInstructionEngine:
    """Engine for micro-instruction prompt engineering"""
    
    def __init__(self, use_jinja2: bool = True):
        """
        Initialize the engine.
        
        Args:
            use_jinja2: Use Jinja2 for advanced templating (default: True)
        """
        self.templates = {}
        self.optimizations = []
        self.use_jinja2 = use_jinja2
        if use_jinja2:
            self.jinja2_engine = Jinja2TemplateEngine()
    
    def register_template(self, template: PromptTemplate) -> None:
        """Register a prompt template"""
        self.templates[template.name] = template
    
    def get_template(self, name: str) -> Optional[PromptTemplate]:
        """Get template by name"""
        return self.templates.get(name)
    
    def create_chain_of_thought_prompt(self, task: str, steps: List[str], 
                                       use_cot: bool = True) -> str:
        """
        Create chain-of-thought prompt with optional Jinja2.
        
        Args:
            task: The task description
            steps: List of reasoning steps
            use_cot: Whether to use CoT (for conditional templates)
        
        Returns:
            Formatted prompt string
        """
        if self.use_jinja2:
            template_str = self.jinja2_engine.create_cot_template(conditional=True)
            result = self.jinja2_engine.render(
                template_str,
                {"task": task, "steps": steps, "use_cot": use_cot},
                cache_key="cot_template"
            )
            return result.output
        else:
            # Legacy implementation
            steps_text = "\n".join([f"{i+1}. {step}" for i, step in enumerate(steps)])
            
            prompt = f"""Task: {task}

Let's break this down step by step:

{steps_text}

Now, let's work through each step:
"""
            return prompt
    
    def create_few_shot_prompt(self, task: str, examples: List[Dict[str, str]], 
                               query: str) -> str:
        """
        Create few-shot learning prompt with Jinja2 loop support.
        
        Args:
            task: Task description
            examples: List of input/output example dicts
            query: The query to solve
        
        Returns:
            Formatted prompt string
        """
        if self.use_jinja2:
            template_str = self.jinja2_engine.create_few_shot_template()
            result = self.jinja2_engine.render(
                template_str,
                {"task": task, "examples": examples, "query": query},
                cache_key="few_shot_template"
            )
            return result.output
        else:
            # Legacy implementation
            examples_text = "\n\n".join([
                f"Input: {ex['input']}\nOutput: {ex['output']}"
                for ex in examples
            ])
            
            prompt = f"""Task: {task}

Here are some examples:

{examples_text}

Now, solve this:
Input: {query}
Output:"""
            return prompt
    
    def decompose_instruction(self, instruction: str) -> List[str]:
        """Decompose complex instruction into micro-instructions"""
        # Simple decomposition (can be enhanced with LLM)
        micro_instructions = [
            "Understand the main task",
            "Identify required information",
            "Break down into sub-tasks",
            "Execute each sub-task",
            "Combine results",
            "Verify output"
        ]
        return micro_instructions
    
    def optimize_prompt(self, prompt: str, feedback: str) -> str:
        """Optimize prompt based on feedback"""
        optimization = {
            'original': prompt,
            'feedback': feedback,
            'optimized': prompt  # Placeholder
        }
        self.optimizations.append(optimization)
        return prompt
