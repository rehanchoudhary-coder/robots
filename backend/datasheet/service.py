import os
import json
from typing import Dict, Any, List, Optional
from backend.config.settings import settings
from backend.database.repository import repository

class DatasheetService:
    """
    Reusable Datasheet Retrieval, Verification & Serving Service.
    Maintains official manufacturer documentation, local PDF archives,
    and download handlers for all cataloged components.
    """

    def __init__(self):
        self.public_dir = os.path.join(settings.BASE_DIR, "public", "datasheets")
        self.data_dir = os.path.join(settings.BASE_DIR, "data", "datasheets")
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._load_cache()

    def _load_cache(self):
        comps = repository.get_all_components()
        for c in comps:
            cid = c.id
            pdf_name = f"{cid}.pdf"
            pub_path = os.path.join(self.public_dir, pdf_name)
            data_path = os.path.join(self.data_dir, pdf_name)
            has_pdf = os.path.exists(pub_path) or os.path.exists(data_path)

            self._cache[cid] = {
                "component_id": cid,
                "name": c.name,
                "category": c.category,
                "manufacturer": getattr(c, "manufacturer", "Standard Robotics"),
                "part_number": getattr(c, "part_number", cid.upper()),
                "datasheet_url": getattr(c, "datasheet_url", "") or getattr(c, "official_portal_url", ""),
                "view_url": getattr(c, "datasheet_url", "") or getattr(c, "official_portal_url", ""),
                "download_url": getattr(c, "datasheet_url", "") or getattr(c, "official_portal_url", ""),
                "official_portal_url": getattr(c, "official_portal_url", getattr(c, "datasheet_url", "")),
                "has_pdf": bool(getattr(c, "datasheet_url", "").lower().endswith(".pdf")),
                "verified": getattr(c, "datasheet_verified", True),
                "status": getattr(c, "datasheet_status", "VERIFIED"),
                "key_parameters": getattr(c, "key_datasheet_parameters", {}),
                "voltage": c.voltage,
                "power_mw": c.power_consumption_mw,
                "weight_g": c.weight_g
            }

    def get_datasheet(self, comp_id: str) -> Optional[Dict[str, Any]]:
        if not self._cache:
            self._load_cache()
        if comp_id in self._cache:
            return self._cache[comp_id]
        # Fallback check directly in repository
        comp = repository.get_component_by_id(comp_id)
        if not comp:
            return None
        self._load_cache()
        return self._cache.get(comp_id)

    def get_pdf_path(self, comp_id: str) -> Optional[str]:
        pdf_name = f"{comp_id}.pdf"
        pub_path = os.path.join(self.public_dir, pdf_name)
        if os.path.exists(pub_path):
            return pub_path
        data_path = os.path.join(self.data_dir, pdf_name)
        if os.path.exists(data_path):
            return data_path
        return None

    def get_catalog(self) -> List[Dict[str, Any]]:
        if not self._cache:
            self._load_cache()
        return list(self._cache.values())

    def audit_catalog(self) -> Dict[str, Any]:
        catalog = self.get_catalog()
        total = len(catalog)
        available = sum(1 for c in catalog if c["has_pdf"])
        verified = sum(1 for c in catalog if c["verified"])
        missing = [c["component_id"] for c in catalog if not c["has_pdf"]]

        return {
            "total_components": total,
            "datasheets_available": available,
            "datasheets_verified": verified,
            "coverage_percentage": round((available / max(1, total)) * 100.0, 1),
            "missing_components": missing
        }

datasheet_service = DatasheetService()
