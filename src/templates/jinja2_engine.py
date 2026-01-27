"""
Jinja2-based Template Engine

Provides advanced templating with conditionals, loops, inheritance, and macros.
Designed for high-performance prompt engineering.
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import time
from jinja2 import Environment, Template, meta, select_autoescape
from jinja2.exceptions import TemplateError, UndefinedError


@dataclass
class RenderResult:
    """Result of template rendering"""
    output: str
    render_time_ms: float
    variables_used: List[str]
    success: bool
    error: Optional[str] = None


class Jinja2TemplateEngine:
    """
    Jinja2-based template engine for prompt engineering.
    
    Features:
    - Variable interpolation
    - Conditional logic (if/elif/else)
    - Loops (for)
    - Template inheritance (extends/blocks)
    - Macros (reusable components)
    - Performance optimization (< 100ms target)
    """
    
    def __init__(self, enable_autoescape: bool = False):
        """
        Initialize the Jinja2 template engine.
        
        Args:
            enable_autoescape: Enable HTML auto-escaping (default: False for prompts)
        """
        self.env = Environment(
            autoescape=select_autoescape() if enable_autoescape else False,
            trim_blocks=True,
            lstrip_blocks=True,
        )
        self._template_cache: Dict[str, Template] = {}
        
        # Register custom filters for prompt engineering
        self.env.filters['enumerate_steps'] = self._enumerate_steps
        self.env.filters['format_examples'] = self._format_examples
    
    def render(self, template_str: str, variables: Dict[str, Any], 
               cache_key: Optional[str] = None) -> RenderResult:
        """
        Render a Jinja2 template with given variables.
        
        Args:
            template_str: Jinja2 template string
            variables: Dictionary of variables to use in template
            cache_key: Optional key for template caching (improves performance)
        
        Returns:
            RenderResult with output, timing, and metadata
        """
        start_time = time.time()
        
        try:
            # Use cached template if available
            if cache_key and cache_key in self._template_cache:
                template = self._template_cache[cache_key]
            else:
                template = self.env.from_string(template_str)
                if cache_key:
                    self._template_cache[cache_key] = template
            
            # Get variables used in template
            ast = self.env.parse(template_str)
            variables_used = list(meta.find_undeclared_variables(ast))
            
            # Render template
            output = template.render(**variables)
            
            render_time_ms = (time.time() - start_time) * 1000
            
            return RenderResult(
                output=output,
                render_time_ms=render_time_ms,
                variables_used=variables_used,
                success=True
            )
            
        except (TemplateError, UndefinedError) as e:
            render_time_ms = (time.time() - start_time) * 1000
            return RenderResult(
                output="",
                render_time_ms=render_time_ms,
                variables_used=[],
                success=False,
                error=str(e)
            )
    
    def create_cot_template(self, conditional: bool = True) -> str:
        """
        Create a Chain-of-Thought template with optional conditional logic.
        
        S1.1: Conditional CoT insertion
        
        Args:
            conditional: Include conditional logic for CoT insertion
        
        Returns:
            Jinja2 template string
        """
        if conditional:
            return """Task: {{ task }}

{% if use_cot %}
Let's break this down step by step:

{% for step in steps %}
{{ loop.index }}. {{ step }}
{% endfor %}

Now, let's work through each step:
{% else %}
Please solve this directly:
{% endif %}
"""
        else:
            return """Task: {{ task }}

Let's break this down step by step:

{% for step in steps %}
{{ loop.index }}. {{ step }}
{% endfor %}

Now, let's work through each step:
"""
    
    def create_few_shot_template(self) -> str:
        """
        Create a Few-shot template with loop expansion.
        
        S1.2: Few-shot loop expansion
        
        Returns:
            Jinja2 template string
        """
        return """Task: {{ task }}

{% if examples %}
Here are some examples:

{% for example in examples %}
Input: {{ example.input }}
Output: {{ example.output }}
{% if not loop.last %}

{% endif %}
{% endfor %}
{% endif %}

Now, solve this:
Input: {{ query }}
Output:"""
    
    def create_base_template(self) -> str:
        """
        Create a base template for inheritance.
        
        S1.3: Template inheritance
        
        Returns:
            Jinja2 template string for base template
        """
        return """{% block header %}
Task: {{ task }}
{% endblock %}

{% block instructions %}
Please complete the following task carefully.
{% endblock %}

{% block examples %}
{% if examples %}
Here are some examples:
{% for example in examples %}
- {{ example }}
{% endfor %}
{% endif %}
{% endblock %}

{% block query %}
{% endblock %}

{% block footer %}
Please provide a detailed response.
{% endblock %}"""
    
    def create_child_template(self, base_template_name: str = "base.j2", 
                             override_blocks: Optional[Dict[str, str]] = None) -> str:
        """
        Create a child template that extends a base template.
        
        S1.3: Template inheritance
        
        Args:
            base_template_name: Name of base template to extend (default: "base.j2")
            override_blocks: Dictionary of block names to override content
        
        Returns:
            Jinja2 template string for child template
        """
        if override_blocks is None:
            override_blocks = {}
        
        # Start with extends directive
        child = f'{{% extends "{base_template_name}" %}}\n\n'
        
        # Add block overrides
        for block_name, content in override_blocks.items():
            child += f"{{% block {block_name} %}}\n{content}\n{{% endblock %}}\n\n"
        
        return child
    
    def register_macro(self, name: str, macro_template: str) -> None:
        """
        Register a reusable macro.
        
        Args:
            name: Name of the macro
            macro_template: Jinja2 macro definition
        """
        # Compile and cache the macro
        self._template_cache[f"macro_{name}"] = self.env.from_string(macro_template)
    
    def get_template_variables(self, template_str: str) -> List[str]:
        """
        Extract all variables used in a template.
        
        Args:
            template_str: Jinja2 template string
        
        Returns:
            List of variable names
        """
        ast = self.env.parse(template_str)
        return list(meta.find_undeclared_variables(ast))
    
    def clear_cache(self) -> None:
        """Clear the template cache."""
        self._template_cache.clear()
    
    # Custom filters for prompt engineering
    @staticmethod
    def _enumerate_steps(steps: List[str]) -> str:
        """Filter to enumerate steps with numbers."""
        return "\n".join([f"{i+1}. {step}" for i, step in enumerate(steps)])
    
    @staticmethod
    def _format_examples(examples: List[Dict[str, str]]) -> str:
        """Filter to format few-shot examples."""
        return "\n\n".join([
            f"Input: {ex['input']}\nOutput: {ex['output']}"
            for ex in examples
        ])


# Pre-defined macros for common patterns
COMMON_MACROS = {
    "cot_steps": """
{% macro cot_steps(steps) %}
{% for step in steps %}
{{ loop.index }}. {{ step }}
{% endfor %}
{% endmacro %}
""",
    
    "few_shot_examples": """
{% macro few_shot_examples(examples) %}
{% for example in examples %}
Input: {{ example.input }}
Output: {{ example.output }}
{% if not loop.last %}

{% endif %}
{% endfor %}
{% endmacro %}
""",
    
    "thinking_section": """
{% macro thinking_section(instruction) %}
<thinking>
{{ instruction }}
</thinking>
{% endmacro %}
"""
}
