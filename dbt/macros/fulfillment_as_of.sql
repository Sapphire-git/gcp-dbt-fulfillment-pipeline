{% macro fulfillment_as_of() %}
    {% set cutoff = var('fulfillment_as_of', none) %}
    {% if cutoff is none %}
        {% if execute %}
            {{ exceptions.raise_compiler_error("Set fulfillment_as_of to a UTC timestamp (YYYY-MM-DDTHH:MM:SSZ).") }}
        {% endif %}
        cast(null as timestamp)
    {% else %}
        {% set parsed = modules.datetime.datetime.strptime(cutoff, '%Y-%m-%dT%H:%M:%SZ') %}
        timestamp('{{ parsed.strftime("%Y-%m-%dT%H:%M:%SZ") }}')
    {% endif %}
{% endmacro %}
