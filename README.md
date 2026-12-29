# 📦 Kubernetes · Where did the request go?

**Two Pods can be running and a Service can still miss both of them.** Follow one request to a tiny PHP page.

[![Lab checks](https://github.com/rubak714/Know-about-Kubernetes/actions/workflows/check.yml/badge.svg)](https://github.com/rubak714/Know-about-Kubernetes/actions/workflows/check.yml)
[Original notebook](docs/original-notes.md) · [Practice sheet](docs/practice.md) · [Check history](https://github.com/rubak714/Know-about-Kubernetes/actions)

## 🌍 The real problem, and who it helps

A developer changed the app label. The web server still starts but the Service has no matching Pods. This lab makes the mismatch easy to reproduce before deployment.

## 🧒 How I would explain it to a 10-year-old

A parcel says “blue team”. Both boxes say “blue teams”. The boxes are there, but the delivery rule needs an exact match.

## 🧩 How it works

```mermaid
flowchart LR
  S[Service port 8080] -->|app: parcel-demo| P[Pod label]
  P --> H[http port 80] --> A[Apache and index.php]
  C[Generated ConfigMap] --> A
```

The [Service](service.yaml) looks for `app: parcel-demo`. Its named port resolves to port 80 in the [Deployment](deployment.yaml). Kustomize bundles [index.php](index.php) into a ConfigMap and updates the reference when the file changes. The readiness check requests `/index.php`.

## 🛠️ Tools I used, and why

- `kubectl kustomize` renders the YAML on the laptop. It needs no cluster.
- Python and PyYAML check the labels, ports and page reference in the rendered output.
- CI also lints PHP and compares the JSON response with the expected values.

## 🚀 Try it yourself

From the repository root, run these commands. Use Python 3.10+ in a virtual environment and kubectl with Kustomize.

```sh
python -m pip install PyYAML==6.0.2
kubectl kustomize .
python -m unittest -v
```

## 📊 Results to check

| Test case | Expected result |
| --- | --- |
| Original resources | Route checks pass |
| Extra letter in selector | No matching Pod |
| Target port named https | Missing port on the container |
| Empty ConfigMap | Readiness page missing |

[Four tests](test_route.py) run locally. With PHP installed, `php index.php` should print `{"status":"ok","service":"parcel-demo"}`.

## 🌱 What I learned, and my proof

A Deployment controls Pod creation. A Service independently finds Pods by label. The PHP command checks the response body and the YAML tests check the wiring.

**Personal run still open.** The [practice sheet](docs/practice.md) gives me a change to predict, test and explain. Automated checks and my own screenshots are separate evidence.

## 🚧 What is left

Check actual readiness and EndpointSlices in a local cluster. Rendering alone cannot establish that Apache started.

## 🙋 Who did what

| Who | Contribution |
| --- | --- |
| Rubaiya Kabir Pranti | Project owner and human contributor. Chose the direction, made project decisions and contributed analysis. |
| Claude (AI assistant) | Assisted with earlier portfolio work and the documentation style used as a reference here. |
| OpenAI Codex (AI assistant) | Prepared this lab refresh, implementation, automated checks and documentation. |

[Original networking diagram](docs/kubernetes_networking_flow.png) · [Earlier packaging example](real_time_project/README.md) · [Kubernetes Services](https://kubernetes.io/docs/concepts/services-networking/service/)
