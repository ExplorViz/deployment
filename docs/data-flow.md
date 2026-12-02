# Data Flow

This diagram shows which data moves between the components of the [Docker Compose stack](/docker) and in which form.

```mermaid
---
config:
  theme: redux-color
---
flowchart TB
  subgraph sources[" "]
    sourcesTitle["Data<br/>Sources"]:::boxtitle
    repos(["Git Repository"])
    apps(["Instrumented<br/>Application"])
    generator["Trace Generator"]
  end

  subgraph ingestion[" "]
    ingestionTitle["Telemetry<br/>Ingestion"]:::boxtitle
    collector["OpenTelemetry<br/>Collector"]
  end

  subgraph stores[" "]
    storesTitle["Data Storage"]:::boxtitle
    clickhouse[("Telemetry<br/>Database")]
    neo4j[("Landscape<br/>Database")]
    mongo[("User<br/>Database")]
  end


  subgraph services[" "]
    servicesTitle["Backend Services"]:::boxtitle
    user["User Service"]
    analyzer["Code Analyzer"]
    collab["Collaboration Service"]
    landscape["Landscape Service"]
    telemetry["Telemetry Service"]
    chatbot["AI Chat Service"]
  end

  frontend["Reverse Proxy"]

  subgraph frontendBox[" "]
    frontendTitle["Frontend<br/>(Browser)"]:::boxtitle
    browser["Frontend<br/>(Single-Page Application)"]
  end

  llm(["LLM Provider"])

  subgraph ide[" "]
    ideTitle["IDE"]:::boxtitle
    subgraph vscode[" "]
      vscodeTitle["Visual Studio Code"]:::boxtitle
      ext["ExplorViz Extension"]
    end
  end

  %% Edge label and bend point drawn as nodes, see the note on the IDE edges below
  vis["visual state<br/>updates"]:::edgelabel
  bend@{ shape: f-circ, label: " " }
  style bend fill:none,stroke:none

  %% IDE
  %% The Frontend and the ExplorViz Extension exchange visual state updates in both directions.
  %% A direct edge would force one of them below the other, so the connection runs over a bend point,
  %% and the leg to the extension passes through a node that serves as the edge label.
  ext -->|"debug telemetry"| collector
  user -->|"tokens"| ext
  bend --- vis
  vis --> ext
  bend ---> browser

  %% Telemetry ingestion
  apps -->|"traces, metrics, logs"| collector
  generator -->|"generated traces"| collector
  collector -->|"traces, metrics, logs"| clickhouse
  collector -->|"recovered<br/>software<br/>structures"| landscape

  %% Landscape tokens
  user -->|"landscape token<br/>events"| landscape
  user <-->|"landscape tokens,<br/> users, snapshots"| mongo

  %% Structure
  landscape <-->|"landscape<br/>structure graph"| neo4j
  repos -->|"source code,<br/>commit history,<br/>contributor data"| analyzer
  analyzer -->|"code structures,<br/>contributor data"| landscape

  %% Queries on stored telemetry
  clickhouse -->|"traces, metrics, logs"| telemetry

  %% Delivery to the browser
  telemetry -->|"traces, metrics, logs,<br/>communication,<br/>timestamps"| frontend
  landscape -->|"landscape<br/>structure"| frontend
  frontend -->|"analysis<br/>requests"| analyzer
  user <-->|"tokens, users,<br/>snapshots"| frontend
  collab <-->|"shared<br/>room<br/>state"| frontend
  chatbot <-->|"chat messages"| frontend
  chatbot <-->|"prompts,<br/>completions"| llm
  frontend <-->|"requests"| browser

  %% Invisible links: they keep the AI Chat Service in the top row and the Sources on the left, which avoids edge crossings
  clickhouse ~~~ chatbot
  neo4j ~~~ analyzer
  %% Invisible links: they keep the IDE at the height of the Frontend
  frontend ~~~~ ext
  frontend ~~~ vis
  telemetry ~~~~ bend

  style vscode fill:#ffffff,stroke:#28253D,stroke-width:2px,rx:20,ry:20
  %% Hides the first 71px of the two edges that start at the invisible bend point (edges 2 and 4, counted from 0
  %% in declaration order). Without this, a loose line end sticks out above the corner of the connection.
  %% The upper-case property name is intended: Mermaid overwrites a lower-case stroke-dasharray on edges without arrowheads.
  linkStyle 2 STROKE-DASHARRAY:0 71 100000
  linkStyle 4 stroke-dasharray:0 71 100000
  classDef edgelabel fill:#cccccc,stroke:none
  classDef boxtitle fill:none,stroke:none,font-weight:bold
```

## Notes

- **Shapes:** Rectangles are services and applications, cylinders are data stores, and rounded shapes are external systems.
- **Ingestion:** The collector receives OTLP on port 4317 (gRPC) and 4318 (HTTP). Each of the traces, metrics and logs pipelines writes the telemetry to ClickHouse and the entities parsed from it to `telemetry.entities`.
- **Landscape tokens:** The User Service publishes token events to `tokens.events`. The Landscape Service consumes them, and so does the token validator extension of the collector. With the default collector configuration (`validate_tokens: false`), telemetry is not rejected based on these tokens, and a default token is inserted when none is set.
- **Same origin:** The browser talks only to the frontend container. Its nginx forwards the requests.

- **Not shown:** the monitoring stack (Prometheus, Grafana, Kafka Lag Exporter), and Keycloak and its database.
Regarding data flow, we do not show progress updates of the Code Analyzer, the flow of self-instrumentation data of the ExplorViz services and that tokens are sent to the OTel Collector for verification (off by default).

## Rendering

The layout depends on the Mermaid version. To get the same result on every system, run `./render.sh`, which renders the diagram with a pinned version of the Mermaid CLI to `data-flow.svg` and `data-flow.pdf`.
