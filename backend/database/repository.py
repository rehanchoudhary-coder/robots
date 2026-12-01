import os
import json
from typing import List, Optional
from backend.config.settings import settings
from backend.models.schemas import ComponentItem, EnvironmentItem

class DataRepository:
    def __init__(self):
        self.components_file = settings.COMPONENTS_FILE
        self.environments_file = settings.ENVIRONMENTS_FILE
        self._components: List[ComponentItem] = []
        self._environments: List[EnvironmentItem] = []
        self.reload_data()

    def reload_data(self):
        """Load or reload JSON data files into memory."""
        if os.path.exists(self.components_file):
            with open(self.components_file, "r", encoding="utf-8") as f:
                raw_c = json.load(f)
                self._components = [ComponentItem(**item) for item in raw_c]
        else:
            self._components = []

        if os.path.exists(self.environments_file):
            with open(self.environments_file, "r", encoding="utf-8") as f:
                raw_e = json.load(f)
                self._environments = [EnvironmentItem(**item) for item in raw_e]
        else:
            self._environments = []

    def get_all_components(self) -> List[ComponentItem]:
        return self._components

    def get_component_by_id(self, comp_id: str) -> Optional[ComponentItem]:
        for c in self._components:
            if c.id == comp_id:
                return c
        return None

    def get_components_by_category(self, category: str) -> List[ComponentItem]:
        return [c for c in self._components if c.category == category]

    def add_component(self, component: ComponentItem) -> ComponentItem:
        for i, c in enumerate(self._components):
            if c.id == component.id:
                self._components[i] = component
                self._save_components()
                return component
        self._components.append(component)
        self._save_components()
        return component

    def _save_components(self):
        os.makedirs(os.path.dirname(self.components_file), exist_ok=True)
        with open(self.components_file, "w", encoding="utf-8") as f:
            json.dump([c.model_dump() for c in self._components], f, indent=2)

    def get_all_environments(self) -> List[EnvironmentItem]:
        return self._environments

    def get_environment_by_id(self, env_id: str) -> Optional[EnvironmentItem]:
        for e in self._environments:
            if e.id == env_id:
                return e
        return None

    def add_environment(self, environment: EnvironmentItem) -> EnvironmentItem:
        for i, e in enumerate(self._environments):
            if e.id == environment.id:
                self._environments[i] = environment
                self._save_environments()
                return environment
        self._environments.append(environment)
        self._save_environments()
        return environment

    def _save_environments(self):
        os.makedirs(os.path.dirname(self.environments_file), exist_ok=True)
        with open(self.environments_file, "w", encoding="utf-8") as f:
            json.dump([e.model_dump() for e in self._environments], f, indent=2)

repository = DataRepository()
