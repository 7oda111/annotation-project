from typing import Dict, List, Optional

class LabelManager:
    def __init__(self):
        self.labels: Dict[str, str] = {}
        self.categories: Dict[str, str] = {}
        self.datasets: Dict[str, List[str]] = {}

    def add_label(self, obj_id: str, label: str) -> None:
        """Add or update a label for an object"""
        self.labels[obj_id] = label
        if label not in self.datasets:
            self.datasets[label] = []

    def correct_label(self, obj_id: str, new_label: str) -> None:
        """Correct/update the label for an object"""
        old_label = self.labels.get(obj_id)
        self.labels[obj_id] = new_label
        
        if new_label not in self.datasets:
            self.datasets[new_label] = []

    def add_category(self, obj_id: str, category: str) -> None:
        """Add a category for an object"""
        self.categories[obj_id] = category

    def get_label(self, obj_id: str) -> str:
        """Get the label for an object"""
        return self.labels.get(obj_id, "unknown")

    def get_category(self, obj_id: str) -> Optional[str]:
        """Get the category for an object"""
        return self.categories.get(obj_id)

    def add_dataset(self, label: str, dataset_id: str) -> None:
        """Associate a dataset ID with a label"""
        if label not in self.datasets:
            self.datasets[label] = []
        if dataset_id not in self.datasets[label]:
            self.datasets[label].append(dataset_id)

    def get_labels_with_dataset_count(self) -> Dict[str, int]:
        """Get all labels with their dataset counts"""
        return {label: len(datasets) for label, datasets in self.datasets.items()}

    def get_all_labels(self) -> List[str]:
        """Get all unique labels"""
        return list(self.datasets.keys())

    def remove_label(self, obj_id: str) -> bool:
        """Remove a label for an object"""
        if obj_id in self.labels:
            del self.labels[obj_id]
            return True
        return False

    def get_stats(self) -> Dict[str, int]:
        """Get statistics about the label manager"""
        return {
            "total_labeled_objects": len(self.labels),
            "total_categories": len(set(self.categories.values())),
            "total_unique_labels": len(self.datasets),
            "total_datasets": sum(len(datasets) for datasets in self.datasets.values())
        }