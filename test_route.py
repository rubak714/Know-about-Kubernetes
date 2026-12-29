"""Inspect the rendered resources offline, without a Kubernetes context."""
import subprocess
import unittest

import yaml


def route_errors(resources):
    service = resources["Service"]["spec"]
    deployment = resources["Deployment"]["spec"]
    template = deployment["template"]
    pod = template["spec"]
    web = pod["containers"][0]
    port = web["ports"][0]
    errors = []
    for selector in (service["selector"], deployment["selector"]["matchLabels"]):
        if not selector or not selector.items() <= template["metadata"]["labels"].items():
            errors.append("selector misses the Pod")
    if service["type"] != "ClusterIP" or service["ports"][0]["port"] != 8080:
        errors.append("expected an internal Service on 8080")
    if service["ports"][0]["targetPort"] != port["name"] or port["containerPort"] != 80:
        errors.append("Service does not reach Apache")
    page = resources["ConfigMap"]
    if pod["volumes"][0]["configMap"]["name"] != page["metadata"]["name"]:
        errors.append("wrong ConfigMap")
    probe = web["readinessProbe"]["httpGet"]
    if probe["port"] != port["name"] or probe["path"] != "/index.php" or "index.php" not in page["data"]:
        errors.append("readiness probe misses PHP page")
    return errors


class RouteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rendered = subprocess.check_output(["kubectl", "kustomize", "."])

    def setUp(self):
        self.resources = {r["kind"]: r for r in yaml.safe_load_all(self.rendered)}

    def test_route(self):
        self.assertEqual(route_errors(self.resources), [])

    def test_typo(self):
        self.resources["Service"]["spec"]["selector"]["app"] = "parcel-demos"
        self.assertEqual(route_errors(self.resources), ["selector misses the Pod"])

    def test_wrong_port(self):
        self.resources["Service"]["spec"]["ports"][0]["targetPort"] = "https"
        self.assertEqual(route_errors(self.resources), ["Service does not reach Apache"])

    def test_wrong_page(self):
        self.resources["ConfigMap"]["data"].clear()
        self.assertEqual(route_errors(self.resources), ["readiness probe misses PHP page"])
