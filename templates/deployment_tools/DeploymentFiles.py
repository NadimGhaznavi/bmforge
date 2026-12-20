"""Copy release artifacts for the deployment targets selected by an upgrade."""

from pathlib import Path
import shutil

from deployment_tools import atomic_output
from deployment_tools.DeploymentConfig import DeploymentConfig
from deployment_tools.ReleaseFiles import ReleaseFiles


class DeploymentFiles:
    def __init__(self, checkout: Path, installation: Path, config: DeploymentConfig) -> None:
        self.config = config
        self._checkout = checkout
        self._installation = installation

    def copy_application(self, targets: frozenset[str]) -> None:
        artifacts = ReleaseFiles(self._checkout, self.config).read()["artifacts"]
        previous = {}
        if (self._installation / self.config.manifest).exists():
            previous = ReleaseFiles(self._installation, self.config).read()["artifacts"]
        full_setup = self.config.full_setup_target in targets
        roots = tuple(folder + "/" for folder in self.config.package_roots)

        def selected(name, artifact):
            return name.startswith(roots) and (full_setup or not targets.isdisjoint(artifact["targets"]))

        for name, artifact in artifacts.items():
            if selected(name, artifact):
                self._copy(name)
        for name, artifact in previous.items():
            if name not in artifacts and selected(name, artifact):
                (self._installation / name).unlink(missing_ok=True)

    def copy_setup(self) -> None:
        for name in self.config.setup_files:
            self._copy(name)

    def complete(self, version: str) -> None:
        """Publish release bookkeeping after the selected deployment work succeeds."""
        source = ReleaseFiles(self._checkout, self.config)
        if version != source.checkout_version() or version != source.read()["releases"][-1]["version"]:
            raise ValueError("Deployment version must match the constants and prepared history")
        self._copy(self.config.version_file)
        self._copy(self.config.manifest)
        with atomic_output(self._installation / self.config.version_marker) as temporary:
            temporary.write_text(version + "\n")

    def _copy(self, name: str) -> None:
        source = self._checkout / name
        destination = self._installation / name
        if destination.exists() and destination.read_bytes() == source.read_bytes():
            return
        with atomic_output(destination) as temporary:
            shutil.copy2(source, temporary)
