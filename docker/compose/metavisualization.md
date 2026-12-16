# ExplorViz Metavisualization

The ExplorViz services are instrumented using OpenTelemetry, such that we can use the OpenTelemetry runtime visualization to visualize ExplorViz itself. To configure ExplorViz for self visualization, you can follow these steps (note that Docker is required).

## Setup

Within the `docker` directory, start the main ExplorViz Docker compose stack:

```sh
docker compose up -d
```

Once all services are up and running, start a second instace of the compose stack using the provided `.env.metavisualization` environment file in addition to the standard environment file:

```sh
docker compose --env-file .env --env-file .env.metavisualization up -d
```

The visualization of ExplorViz will be available at http://localhost:8080 by default. To create telemetry for visualization, you can access the instrumented frontend instance at http://localhost:28080. This instrumented frontend can be supplied with data either by analyzing a Git repository, or by accessing the (instrumented) trace generator utility at http://localhost:18079.

## Shutdown

Note that to stop either instance, you need to provide the same environment file to the `down` command as was provided to the `up` command:

```sh
# Stop the main compose stack instance
docker compose down

# Stop the secondary stack instance
docker compose --env-file .env --env-file .env.metavisualization down
```

Alternatively, you can provide the compose project name to the `down` command:

```sh
# Stop the main compose stack instance
docker compose -p explorviz down
# Stop the secondary stack instance
docker compose -p explorviz-instrumented down
```

## Compatibility Caveats

The Go auto-instrumentation (used by e.g., `telemetry-service`) relies on the [OpenTelemetry eBPF Instrumentation](https://opentelemetry.io/docs/zero-code/obi/). Since this instrumentation is only supported on Linux operating systems, services relying on eBPF instrumentation will not work be visualized under Windows or macOS.
