# micro-instruction-engineering
Systematic methodology for prompt optimization &amp; AI reasoning

## Features

### Jinja2 Template Engine (New!)
Advanced templating for prompt engineering with:
- **Conditional CoT insertion**: Dynamically enable/disable Chain-of-Thought
- **Few-shot loop expansion**: Render varying numbers of examples
- **Template inheritance**: Reusable base templates with block overrides
- **Performance**: < 100ms rendering time, 100% template reusability

See [Jinja2 Template Engine Documentation](docs/JINJA2_TEMPLATE_ENGINE.md) for details.

## Quick Start

```bash
pip install -r requirements.txt
python examples/jinja2_templates_demo.py
```

