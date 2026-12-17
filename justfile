# https://just.systems

alias d := dev

dev: upgrade
    uv run fastapi dev api/main.py

alias m := upgrade

# meta_db first: its migration imports the cache rows out of data_db before data_db drops them
upgrade:
    uv run alembic -n meta_db upgrade heads
    uv run alembic -n data_db upgrade heads

downgrade:
    uv run alembic -n meta_db downgrade base
    uv run alembic -n data_db downgrade base

check:
    uv run alembic -n meta_db check
    uv run alembic -n data_db check

alias s := scrape

scrape:
    uv run -m scraper.main

# Local embedding server for semantic search, in the foreground (Ctrl+C stops it; model kept in the vvzapi-ollama volume)
ollama:
    docker run --rm --init --name vvzapi-ollama -p 11434:11434 -e OLLAMA_KEEP_ALIVE=-1 -v vvzapi-ollama:/root/.ollama --entrypoint sh ollama/ollama:0.40.22 -c '(until ollama list >/dev/null 2>&1; do sleep 1; done; ollama pull embeddinggemma:300m) & exec ollama serve'

# Embed changed courses into the local DB without crawling (needs `just ollama` and EMBEDDING_URL in .env; migrates first)
embed: upgrade
    uv run python -c "from scraper.main import update_embeddings; update_embeddings()"

alias tw := tailwind

tailwind:
    tailwindcss -i api/static/tw.css -o api/static/globals.css --watch

install_daisy:
    curl -sLo api/static/daisyui.mjs https://github.com/saadeghi/daisyui/releases/latest/download/daisyui.mjs
    curl -sLo api/static/daisyui-theme.mjs https://github.com/saadeghi/daisyui/releases/latest/download/daisyui-theme.mjs

# update all uv packages
upgrade-deps:
    uv lock --upgrade
    uv sync

test_jinja:
    uv run scripts/check_jinjax.py api/templates/ -g content url_for catalog version -f trim_float urlquote strip_section_filters

test: test_jinja
    uv run basedpyright
    uv run djlint api/templates/ --lint
    uv run djlint api/templates/ --check
    uv run ruff format --check api/ scraper/
    uv run ruff check
    uv run pytest

# Checks for API endpoints using Schemathesis (fuzzing)
schemathesis:
    uvx schemathesis run http://localhost:8000/openapi.json --checks all --exclude-checks negative_data_rejection

lighthouse PATH="":
    lighthouse http://localhost:8000{{ PATH }} --output-path=localhost.html

alias dau := debug_all_units

debug_all_units SEMKEZ:
    uv run scrapy parse --spider=units -c parse_start_url "https://www.vvz.ethz.ch/Vorlesungsverzeichnis/sucheLehrangebot.view?lang=de&semkez={{ SEMKEZ }}&seite=0"

alias du := debug_single_unit

debug_single_unit SEMKEZ UNITID:
    uv run scrapy parse --spider=units -c parse_unit "https://www.vvz.ethz.ch/Vorlesungsverzeichnis/lerneinheit.view?semkez={{ SEMKEZ }}&ansicht=ALLE&lerneinheitId={{ UNITID }}&lang=en"

alias dal := debug_all_lecturers

debug_all_lecturers SEMKEZ:
    uv run scrapy parse --spider=lecturers -c parse_start_url "https://www.vvz.ethz.ch/Vorlesungsverzeichnis/sucheDozierende.view?lang=de&semkez={{ SEMKEZ }}&seite=0"

jaeger:
    docker run --rm --name jaeger \
      -p 16686:16686 \
      -p 4317:4317 \
      -p 4318:4318 \
      -p 5778:5778 \
      -p 9411:9411 \
      cr.jaegertracing.io/jaegertracing/jaeger:2.15.0

alias ch := clickhouse

# SQL shell against the local analytics ClickHouse
clickhouse:
    docker exec -it vvzapi-clickhouse clickhouse-client --user vvzapi --password vvzapi-dev-password --database vvzapi

alias a := analytics

# Local Grafana + Prometheus + InfluxDB analytics stack (host networking)
analytics:
    docker compose -f dashboard/docker-compose.yml up -d

analytics-down:
    docker compose -f dashboard/docker-compose.yml down

analytics-logs:
    docker compose -f dashboard/docker-compose.yml logs -f
