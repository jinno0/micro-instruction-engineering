# Copilot Instructions for Micro-Instruction Engineering

## Project Overview
Micro-instruction-engineering is a systematic methodology for prompt optimization and AI reasoning. The project focuses on:
- Prompt engineering optimization techniques
- Evaluation metrics for prompt effectiveness
- Template management for reusable prompts
- Research-focused prompt engineering methodologies

## Tech Stack
- **Language:** Python 3.x
- **LLM APIs:** OpenAI, Anthropic
- **Data Analysis:** NumPy, Pandas, Scikit-learn
- **Visualization:** Matplotlib, Seaborn
- **Notebooks:** Jupyter, IPyKernel
- **Utilities:** python-dotenv, tqdm, PyYAML

## Repository Structure
```
src/
├── evaluation/          # Prompt evaluation metrics and tools
├── optimization/        # Prompt optimization algorithms
└── templates/          # Prompt template management

examples/               # Usage examples
.concept/              # Concept sync system output
```

## Coding Standards

### Python Style
- Follow PEP 8 style guidelines
- Use type hints for all function signatures
- Use dataclasses for structured data
- Prefer composition over inheritance
- Write descriptive docstrings in Google or NumPy format

### Code Organization
- Keep modules focused and single-purpose
- Use meaningful variable and function names
- Group related functions into classes when appropriate
- Keep functions small and focused (ideally under 50 lines)

### Type Hints
- Always include type hints for function parameters and return values
- Use `Optional[T]` for nullable types
- Use `List[T]`, `Dict[K, V]` from typing module
- Example:
  ```python
  def optimize(self, prompt: str, task_type: str = "general") -> OptimizationResult:
      """Optimize a prompt for better performance."""
      ...
  ```

### Documentation
- Every module should have a module-level docstring
- Every class should have a class docstring
- Every public method should have a docstring
- Include Args, Returns, and Raises sections in docstrings when applicable
- Documentation is as important as implementation

## Architecture Patterns

### Design Principles
- Systematic and reproducible approaches
- Data-driven decision making
- Clear separation of concerns
- Template-based reusability

### Key Components
1. **Template System:** Structured prompt templates with validation
2. **Optimization Engine:** Multiple optimization techniques (chain-of-thought, few-shot, etc.)
3. **Evaluation Framework:** Metrics for measuring prompt effectiveness
4. **Micro-Instruction Decomposer:** Breaking complex tasks into manageable steps

### Dataclass Usage
- Use `@dataclass` decorator for structured data
- Define clear field types
- Example:
  ```python
  @dataclass
  class PromptTemplate:
      name: str
      description: str
      template: str
      variables: List[str]
      examples: List[Dict[str, Any]]
      metadata: Dict[str, Any]
  ```

## Development Workflow

### Getting Started
1. Install dependencies: `pip install -r requirements.txt`
2. Run examples: `python examples/basic_usage.py`
3. Use virtual environment for isolation

### Testing
- Write tests for new functionality
- Ensure test coverage for critical paths
- Tests should be reproducible and isolated
- Place tests in appropriate test modules

### Environment Setup
- Store API keys and secrets in `.env` file (never commit)
- Use `python-dotenv` to load environment variables
- Never hardcode sensitive information

## Concept Sync System

### Overview
This project uses the Concept Sync System v0.3 for maintaining conceptual consistency across specifications, design, and implementation.

### Key Files
- `.concept/ontology.yml` - Canonical terms dictionary
- `.concept/invariants.yml` - Project invariants
- `.concept/ambiguities.yml` - Detected ambiguities with AUTO decisions
- `.concept/conflicts.yml` - Contradictions between claims
- `.concept/decisions.md` - Active AUTO decisions

### When to Update
Run concept sync after significant changes to:
- Requirements or specifications
- Design documents
- Implementation code
- Test suites

### Bloat Control
- Aggressive GC and budget management
- Keep concept files focused and relevant
- Remove outdated concepts regularly

## Security and Best Practices

### API Keys and Secrets
- Never commit API keys or secrets to the repository
- Use environment variables for configuration
- Store credentials in `.env` file (gitignored)
- Use `python-dotenv` to load environment variables

### Error Handling
- Handle potential errors appropriately
- Provide meaningful error messages
- Use try-except blocks for external API calls
- Log errors for debugging

### Code Quality
- Keep code DRY (Don't Repeat Yourself)
- Validate inputs before processing
- Return early to reduce nesting
- Use context managers for resource handling

## Additional Guidelines

### Dependencies
- Only add new dependencies when absolutely necessary
- Keep dependencies updated and secure
- Document why each major dependency is needed
- Use specific version pins in `requirements.txt`

### Examples and Documentation
- Provide usage examples for new features
- Update documentation when adding new functionality
- Include inline comments for complex logic
- Keep README.md up to date

### Research Focus
- Emphasize reproducible techniques
- Document experimental approaches
- Include references to papers or methodologies
- Maintain scientific rigor in evaluations

## Common Patterns

### Creating Prompts
```python
# Use template system for reusable prompts
template = PromptTemplate(
    name="analysis",
    description="Analysis prompt template",
    template="Analyze {topic} considering {aspects}",
    variables=["topic", "aspects"],
    examples=[],
    metadata={}
)
```

### Optimization Flow
```python
# Optimize prompts systematically
optimizer = PromptOptimizer()
result = optimizer.optimize(
    prompt=original_prompt,
    task_type="coding",
    target_improvement=0.2,
    max_iterations=5
)
```

### Decomposition Pattern
```python
# Break complex tasks into micro-instructions
decomposer = MicroInstructionDecomposer()
micro_instructions = decomposer.decompose(complex_instruction)
prompt = decomposer.create_decomposed_prompt(complex_instruction)
```

## Resources
- Project README: `/README.md`
- Claude Instructions: `/CLAUDE.md`
- Agent Documentation: `/AGENTS.md`
- Concept Sync Output: `.concept/` directory
