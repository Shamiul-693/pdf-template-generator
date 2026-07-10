from phoenix.otel import register
from openinference.instrumentation.openai import OpenAIInstrumentor


def setup_tracing():
    tracer_provider = register(
        project_name="llm-pdf",
        endpoint="http://localhost:4317",
    )

    OpenAIInstrumentor().instrument(tracer_provider=tracer_provider)

    return tracer_provider.get_tracer(__name__)