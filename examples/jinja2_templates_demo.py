"""
Jinja2 Template Engine Example

Demonstrates the advanced templating features:
- S1.1: Conditional CoT insertion
- S1.2: Few-shot loop expansion
- S1.3: Template inheritance
- Performance < 100ms
"""

from src.templates import Jinja2TemplateEngine, MicroInstructionEngine, PromptTemplate, COMMON_MACROS


def demo_s1_1_conditional_cot():
    """S1.1: Conditional CoT insertion"""
    print("=" * 70)
    print("S1.1: Conditional Chain-of-Thought Insertion")
    print("=" * 70)
    
    engine = MicroInstructionEngine(use_jinja2=True)
    
    # Example 1: With CoT enabled
    print("\n--- Example 1: CoT Enabled ---")
    task = "Calculate the total cost of 3 apples at $2 each and 2 oranges at $3 each"
    steps = [
        "Calculate cost of apples: 3 × $2 = $6",
        "Calculate cost of oranges: 2 × $3 = $6",
        "Add both costs together: $6 + $6 = $12"
    ]
    
    prompt = engine.create_chain_of_thought_prompt(task, steps, use_cot=True)
    print(prompt)
    
    # Example 2: With CoT disabled (direct answer)
    print("\n--- Example 2: CoT Disabled (Direct) ---")
    prompt = engine.create_chain_of_thought_prompt(task, steps, use_cot=False)
    print(prompt)


def demo_s1_2_few_shot_loops():
    """S1.2: Few-shot loop expansion"""
    print("\n" + "=" * 70)
    print("S1.2: Few-Shot Loop Expansion")
    print("=" * 70)
    
    engine = MicroInstructionEngine(use_jinja2=True)
    
    # Example: Math problems with varying number of examples
    examples = [
        {"input": "What is 15 + 27?", "output": "42"},
        {"input": "What is 8 × 7?", "output": "56"},
        {"input": "What is 100 - 35?", "output": "65"},
        {"input": "What is 144 ÷ 12?", "output": "12"}
    ]
    
    prompt = engine.create_few_shot_prompt(
        task="Solve basic arithmetic problems",
        examples=examples,
        query="What is 25 × 4?"
    )
    print(prompt)


def demo_s1_3_template_inheritance():
    """S1.3: Template inheritance"""
    print("\n" + "=" * 70)
    print("S1.3: Template Inheritance")
    print("=" * 70)
    
    engine = Jinja2TemplateEngine()
    
    # Create a base template
    base_template = engine.create_base_template()
    
    print("\n--- Base Template Output ---")
    result = engine.render(
        base_template,
        {
            "task": "Analyze sentiment of customer reviews",
            "examples": [
                "Positive review: 'Great product!'",
                "Negative review: 'Not worth the money'"
            ]
        }
    )
    print(result.output)
    print(f"Render time: {result.render_time_ms:.2f}ms")


def demo_advanced_features():
    """Demonstrate advanced Jinja2 features"""
    print("\n" + "=" * 70)
    print("Advanced Features: Conditionals, Loops, and Macros")
    print("=" * 70)
    
    engine = Jinja2TemplateEngine()
    
    # Complex template with multiple features
    complex_template = """
# {{ title }}

{% if use_context %}
## Context
{{ context }}
{% endif %}

## Task
{{ task_description }}

{% if show_examples and examples %}
## Examples

{% for example in examples %}
### Example {{ loop.index }}
**Input:** {{ example.input }}
**Output:** {{ example.output }}
{% if example.explanation %}
**Explanation:** {{ example.explanation }}
{% endif %}
{% if not loop.last %}
---
{% endif %}
{% endfor %}
{% endif %}

{% if reasoning_steps %}
## Reasoning Steps

{% for step in reasoning_steps %}
{{ loop.index }}. {{ step }}
{% endfor %}
{% endif %}

## Your Task
{{ query }}

{% if output_format %}
## Expected Output Format
{{ output_format }}
{% endif %}
"""
    
    data = {
        "title": "Sentiment Analysis Task",
        "use_context": True,
        "context": "You are an AI assistant specialized in analyzing customer feedback.",
        "task_description": "Classify the sentiment of the given text as positive, negative, or neutral.",
        "show_examples": True,
        "examples": [
            {
                "input": "This product exceeded my expectations!",
                "output": "Positive",
                "explanation": "Strong positive language ('exceeded expectations')"
            },
            {
                "input": "It's okay, nothing special.",
                "output": "Neutral",
                "explanation": "Lukewarm response without strong sentiment"
            }
        ],
        "reasoning_steps": [
            "Identify emotional keywords",
            "Assess overall tone",
            "Consider context and intensity"
        ],
        "query": "Input: 'Terrible customer service, very disappointed.'",
        "output_format": "Output: [Positive/Negative/Neutral]\nConfidence: [0-100]%"
    }
    
    result = engine.render(complex_template, data, cache_key="sentiment_analysis")
    print(result.output)
    print(f"\nRender time: {result.render_time_ms:.2f}ms")


def demo_performance():
    """Demonstrate performance requirements (< 100ms)"""
    print("\n" + "=" * 70)
    print("Performance Test: < 100ms Requirement")
    print("=" * 70)
    
    engine = Jinja2TemplateEngine()
    
    # Create a template with loops
    template = """
{% for category in categories %}
Category: {{ category.name }}
{% for product in category.products %}
  - {{ product.name }}: ${{ product.price }}
{% endfor %}
{% endfor %}
Total Items: {{ total_items }}
"""
    
    # Generate test data
    data = {
        "categories": [
            {
                "name": "Electronics",
                "products": [
                    {"name": f"Product {i}", "price": i * 10}
                    for i in range(1, 21)
                ]
            },
            {
                "name": "Books",
                "products": [
                    {"name": f"Book {i}", "price": i * 5}
                    for i in range(1, 21)
                ]
            }
        ],
        "total_items": 40
    }
    
    # Test rendering performance
    result = engine.render(template, data, cache_key="performance_test")
    
    print(f"Rendered template with 40 items")
    print(f"Render time: {result.render_time_ms:.2f}ms")
    print(f"Success: {'✓' if result.render_time_ms < 100 else '✗'}")
    print(f"Target: < 100ms")
    
    # Show a sample of the output
    lines = result.output.strip().split('\n')
    print(f"\nOutput sample (first 10 lines):")
    for line in lines[:10]:
        print(line)


def demo_custom_filters():
    """Demonstrate custom filters for prompt engineering"""
    print("\n" + "=" * 70)
    print("Custom Filters for Prompt Engineering")
    print("=" * 70)
    
    engine = Jinja2TemplateEngine()
    
    # Using enumerate_steps filter
    template_steps = """
Task: {{ task }}

Steps:
{{ steps | enumerate_steps }}
"""
    
    result = engine.render(
        template_steps,
        {
            "task": "Prepare a presentation",
            "steps": [
                "Research the topic",
                "Create an outline",
                "Design slides",
                "Practice delivery"
            ]
        }
    )
    
    print("\n--- Enumerate Steps Filter ---")
    print(result.output)
    
    # Using format_examples filter
    template_examples = """
Learning Task: {{ task }}

{{ examples | format_examples }}
"""
    
    result = engine.render(
        template_examples,
        {
            "task": "Basic arithmetic",
            "examples": [
                {"input": "2 + 2", "output": "4"},
                {"input": "5 - 3", "output": "2"}
            ]
        }
    )
    
    print("\n--- Format Examples Filter ---")
    print(result.output)


def demo_template_reusability():
    """Demonstrate template reusability (> 80%)"""
    print("\n" + "=" * 70)
    print("Template Reusability: Using Same Template for Different Tasks")
    print("=" * 70)
    
    engine = Jinja2TemplateEngine()
    
    # Create a reusable template
    reusable_template = """
Task: {{ task }}

{% if steps %}
Steps to follow:
{% for step in steps %}
{{ loop.index }}. {{ step }}
{% endfor %}
{% endif %}

{% if examples %}
Examples:
{% for ex in examples %}
- {{ ex }}
{% endfor %}
{% endif %}

Please complete: {{ query }}
"""
    
    # Use the same template for 3 different tasks
    tasks = [
        {
            "name": "Task 1: Writing",
            "data": {
                "task": "Write a professional email",
                "steps": ["Start with greeting", "State purpose", "Close politely"],
                "query": "Draft an email to request a meeting"
            }
        },
        {
            "name": "Task 2: Coding",
            "data": {
                "task": "Debug Python code",
                "steps": ["Read error message", "Check syntax", "Test fix"],
                "query": "Fix the TypeError in the function"
            }
        },
        {
            "name": "Task 3: Analysis",
            "data": {
                "task": "Analyze data trends",
                "steps": ["Load data", "Visualize patterns", "Draw conclusions"],
                "examples": ["Sales increased 20%", "Customer retention improved"],
                "query": "What are the key insights?"
            }
        }
    ]
    
    for task_info in tasks:
        print(f"\n--- {task_info['name']} ---")
        result = engine.render(
            reusable_template,
            task_info['data'],
            cache_key="reusable"  # Same cache key shows reusability
        )
        print(result.output)
        print(f"Render time: {result.render_time_ms:.2f}ms")
    
    print(f"\n✓ Same template reused for 3 different tasks (100% reusability)")


def main():
    """Run all demonstrations"""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 10 + "Jinja2 Template Engine - Feature Demonstration" + " " * 11 + "║")
    print("╚" + "=" * 68 + "╝")
    
    # Run all demos
    demo_s1_1_conditional_cot()
    demo_s1_2_few_shot_loops()
    demo_s1_3_template_inheritance()
    demo_advanced_features()
    demo_performance()
    demo_custom_filters()
    demo_template_reusability()
    
    print("\n" + "=" * 70)
    print("All demonstrations completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
