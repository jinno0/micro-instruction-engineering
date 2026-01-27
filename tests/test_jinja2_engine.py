"""
Tests for Jinja2 Template Engine

Tests cover:
- S1.1: Conditional CoT insertion
- S1.2: Few-shot loop expansion
- S1.3: Template inheritance
- Performance requirements (< 100ms)
"""

import pytest
import time
from src.templates.jinja2_engine import Jinja2TemplateEngine, RenderResult, COMMON_MACROS
from src.templates.prompt_template import PromptTemplate, MicroInstructionEngine


class TestJinja2TemplateEngine:
    """Test suite for Jinja2TemplateEngine"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.engine = Jinja2TemplateEngine()
    
    def test_basic_rendering(self):
        """Test basic variable interpolation"""
        template = "Hello {{ name }}!"
        result = self.engine.render(template, {"name": "World"})
        
        assert result.success
        assert result.output == "Hello World!"
        assert "name" in result.variables_used
        assert result.render_time_ms < 100  # Performance requirement
    
    def test_conditional_logic(self):
        """Test conditional branching"""
        template = """
{% if show_greeting %}
Hello {{ name }}!
{% else %}
Goodbye {{ name }}!
{% endif %}
"""
        # Test with condition True
        result = self.engine.render(template, {"show_greeting": True, "name": "Alice"})
        assert result.success
        assert "Hello Alice!" in result.output
        
        # Test with condition False
        result = self.engine.render(template, {"show_greeting": False, "name": "Bob"})
        assert result.success
        assert "Goodbye Bob!" in result.output
    
    def test_loop_expansion(self):
        """Test for loop functionality"""
        template = """
{% for item in items %}
{{ loop.index }}. {{ item }}
{% endfor %}
"""
        result = self.engine.render(template, {"items": ["apple", "banana", "cherry"]})
        
        assert result.success
        assert "1. apple" in result.output
        assert "2. banana" in result.output
        assert "3. cherry" in result.output
    
    def test_nested_loops(self):
        """Test nested loop structures"""
        template = """
{% for category in categories %}
Category: {{ category.name }}
{% for product in category.products %}
  - {{ product }}
{% endfor %}
{% endfor %}
"""
        data = {
            "categories": [
                {"name": "Fruits", "products": ["apple", "banana"]},
                {"name": "Vegetables", "products": ["carrot", "broccoli"]}
            ]
        }
        result = self.engine.render(template, data)
        
        assert result.success
        assert "Category: Fruits" in result.output
        assert "- apple" in result.output
        assert "Category: Vegetables" in result.output
    
    def test_cot_template_creation(self):
        """S1.1: Test conditional CoT insertion"""
        # With CoT enabled
        template = self.engine.create_cot_template(conditional=True)
        result = self.engine.render(
            template,
            {
                "task": "Calculate 2+2",
                "steps": ["Add numbers", "Verify result"],
                "use_cot": True
            }
        )
        
        assert result.success
        assert "Let's break this down step by step:" in result.output
        assert "1. Add numbers" in result.output
        assert "2. Verify result" in result.output
        
        # With CoT disabled
        result = self.engine.render(
            template,
            {
                "task": "Calculate 2+2",
                "steps": ["Add numbers", "Verify result"],
                "use_cot": False
            }
        )
        
        assert result.success
        assert "Please solve this directly:" in result.output
        assert "Let's break this down" not in result.output
    
    def test_few_shot_template_creation(self):
        """S1.2: Test few-shot loop expansion"""
        template = self.engine.create_few_shot_template()
        examples = [
            {"input": "2 + 2", "output": "4"},
            {"input": "3 × 3", "output": "9"},
            {"input": "10 - 5", "output": "5"}
        ]
        
        result = self.engine.render(
            template,
            {
                "task": "Solve math problems",
                "examples": examples,
                "query": "4 + 4"
            }
        )
        
        assert result.success
        assert "Input: 2 + 2" in result.output
        assert "Output: 4" in result.output
        assert "Input: 3 × 3" in result.output
        assert "Output: 9" in result.output
        assert "Input: 4 + 4" in result.output
    
    def test_base_template_creation(self):
        """S1.3: Test template inheritance - base template"""
        base_template = self.engine.create_base_template()
        
        result = self.engine.render(
            base_template,
            {
                "task": "Test task",
                "examples": ["Example 1", "Example 2"]
            }
        )
        
        assert result.success
        assert "Task: Test task" in result.output
        assert "Example 1" in result.output
        assert "Example 2" in result.output
    
    def test_template_caching(self):
        """Test template caching for performance"""
        template = "Hello {{ name }}!"
        
        # First render - should cache
        result1 = self.engine.render(template, {"name": "Alice"}, cache_key="greeting")
        time1 = result1.render_time_ms
        
        # Second render - should use cache
        result2 = self.engine.render(template, {"name": "Bob"}, cache_key="greeting")
        time2 = result2.render_time_ms
        
        assert result1.success and result2.success
        assert result2.output == "Hello Bob!"
        # Cached version should be faster or similar
        assert time2 <= time1 * 2  # Allow some variance
    
    def test_performance_requirement(self):
        """Test that rendering meets < 100ms requirement"""
        # Complex template with loops and conditionals
        template = """
Task: {{ task }}

{% if use_examples %}
Examples:
{% for example in examples %}
{{ loop.index }}. Input: {{ example.input }}, Output: {{ example.output }}
{% endfor %}
{% endif %}

{% if use_steps %}
Steps:
{% for step in steps %}
- {{ step }}
{% endfor %}
{% endif %}
"""
        
        data = {
            "task": "Performance test",
            "use_examples": True,
            "examples": [{"input": f"test{i}", "output": f"result{i}"} for i in range(10)],
            "use_steps": True,
            "steps": [f"Step {i}" for i in range(10)]
        }
        
        result = self.engine.render(template, data)
        
        assert result.success
        assert result.render_time_ms < 100  # Success criterion
    
    def test_get_template_variables(self):
        """Test extraction of template variables"""
        template = "Hello {{ name }}, your score is {{ score }}!"
        variables = self.engine.get_template_variables(template)
        
        assert "name" in variables
        assert "score" in variables
        assert len(variables) == 2
    
    def test_error_handling(self):
        """Test error handling for invalid templates"""
        # Invalid syntax
        template = "Hello {{ undefined_var"
        result = self.engine.render(template, {})
        
        assert not result.success
        assert result.error is not None
    
    def test_custom_filters(self):
        """Test custom filters for prompt engineering"""
        # Test enumerate_steps filter
        template = "{{ steps | enumerate_steps }}"
        result = self.engine.render(template, {"steps": ["First", "Second", "Third"]})
        
        assert result.success
        assert "1. First" in result.output
        assert "2. Second" in result.output
        
        # Test format_examples filter
        template = "{{ examples | format_examples }}"
        examples = [
            {"input": "a", "output": "b"},
            {"input": "c", "output": "d"}
        ]
        result = self.engine.render(template, {"examples": examples})
        
        assert result.success
        assert "Input: a" in result.output
        assert "Output: b" in result.output


class TestPromptTemplateJinja2Integration:
    """Test integration of Jinja2 with PromptTemplate"""
    
    def test_prompt_template_jinja2_format(self):
        """Test PromptTemplate with Jinja2 enabled"""
        template = PromptTemplate(
            name="test_template",
            description="Test template",
            template="Hello {{ name }}!",
            variables=["name"],
            examples=[],
            metadata={},
            use_jinja2=True
        )
        
        output = template.format(name="World")
        assert output == "Hello World!"
    
    def test_prompt_template_render_method(self):
        """Test render() method returns RenderResult"""
        template = PromptTemplate(
            name="test_template",
            description="Test template",
            template="Task: {{ task }}",
            variables=["task"],
            examples=[],
            metadata={},
            use_jinja2=True
        )
        
        result = template.render(task="Test task")
        
        assert isinstance(result, RenderResult)
        assert result.success
        assert result.output == "Task: Test task"
        assert result.render_time_ms < 100
    
    def test_prompt_template_legacy_format(self):
        """Test that legacy format still works"""
        template = PromptTemplate(
            name="legacy_template",
            description="Legacy template",
            template="Hello {name}!",
            variables=["name"],
            examples=[],
            metadata={},
            use_jinja2=False
        )
        
        output = template.format(name="World")
        assert output == "Hello World!"


class TestMicroInstructionEngineJinja2:
    """Test MicroInstructionEngine with Jinja2"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.engine = MicroInstructionEngine(use_jinja2=True)
    
    def test_create_cot_with_jinja2(self):
        """Test CoT prompt creation with Jinja2"""
        prompt = self.engine.create_chain_of_thought_prompt(
            task="Solve 2+2",
            steps=["Add the numbers", "Verify the result"],
            use_cot=True
        )
        
        assert "Task: Solve 2+2" in prompt
        assert "1. Add the numbers" in prompt
        assert "2. Verify the result" in prompt
    
    def test_create_cot_conditional_disabled(self):
        """Test CoT with conditional disabled"""
        prompt = self.engine.create_chain_of_thought_prompt(
            task="Solve 2+2",
            steps=["Add the numbers"],
            use_cot=False
        )
        
        assert "Task: Solve 2+2" in prompt
        assert "Please solve this directly:" in prompt
        assert "Let's break this down" not in prompt
    
    def test_create_few_shot_with_jinja2(self):
        """Test few-shot prompt creation with Jinja2"""
        examples = [
            {"input": "1+1", "output": "2"},
            {"input": "2+2", "output": "4"}
        ]
        
        prompt = self.engine.create_few_shot_prompt(
            task="Math problems",
            examples=examples,
            query="3+3"
        )
        
        assert "Task: Math problems" in prompt
        assert "Input: 1+1" in prompt
        assert "Output: 2" in prompt
        assert "Input: 3+3" in prompt
    
    def test_legacy_mode(self):
        """Test that legacy mode still works"""
        engine = MicroInstructionEngine(use_jinja2=False)
        
        prompt = engine.create_chain_of_thought_prompt(
            task="Test",
            steps=["Step 1"],
            use_cot=True  # This parameter is ignored in legacy mode
        )
        
        assert "Task: Test" in prompt
        assert "1. Step 1" in prompt


class TestTemplateReusability:
    """Test template reusability metric (> 80%)"""
    
    def test_macro_reusability(self):
        """Test that macros can be reused across templates"""
        engine = Jinja2TemplateEngine()
        
        # Use the same CoT template for different tasks
        cot_template = engine.create_cot_template(conditional=True)
        
        # Task 1
        result1 = engine.render(
            cot_template,
            {
                "task": "Task 1",
                "steps": ["Step A", "Step B"],
                "use_cot": True
            },
            cache_key="cot"
        )
        
        # Task 2 - reusing same template
        result2 = engine.render(
            cot_template,
            {
                "task": "Task 2",
                "steps": ["Step X", "Step Y", "Step Z"],
                "use_cot": True
            },
            cache_key="cot"
        )
        
        assert result1.success and result2.success
        assert "Task 1" in result1.output
        assert "Task 2" in result2.output
        assert "Step A" in result1.output
        assert "Step X" in result2.output


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
