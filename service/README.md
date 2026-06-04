# OpenDataLoader PDF — HTTP service

A thin REST wrapper around the OpenDataLoader PDF engine so automation tools
(e.g. **n8n**) can extract structured data from PDFs over HTTP. Built for the
AMEX invoice-capture workflow, but generic.

## Endpoints

| Method | Path       | Description                                                        |
|--------|------------|--------------------------------------------------------------------|
| GET    | `/health`  | Liveness check → `{"status":"ok"}`                                 |
| POST   | `/convert` | Multipart upload (field `file`) → `{filename, markdown, json}`     |

`markdown` is clean text + tables (good for field extraction / LLMs); `json` is
the full layout structure with bounding boxes.

### Auth (optional)
If the `ODL_API_KEY` env var is set, every request must include header
`X-API-Key: <key>`. Leave it unset for an unauthenticated service on a trusted
internal network.

## Run with Docker

```bash
cd service
docker compose up -d --build
# health check
curl http://localhost:5050/health
# convert a PDF
curl -F "file=@invoice.pdf" http://localhost:5050/convert
```

The image installs a headless JRE (OpenJDK 17) and `pip install opendataloader-pdf`,
which **bundles the engine JAR** — no separate Maven build needed. To use a JAR
built from this repo instead, run `mvn package` in `java/` and `COPY` it over the
bundled one in the Dockerfile.

## Connect to n8n

If n8n runs in Docker, put this service on the **same docker network** (see the
commented `networks:` block in `docker-compose.yml`) and call it from an
**HTTP Request** node at:

```
http://opendataloader-pdf:5050/convert
```

Send the PDF as multipart form-data with binary field name `file`. If n8n is not
in Docker, expose the port and use `http://<host>:5050/convert`.
