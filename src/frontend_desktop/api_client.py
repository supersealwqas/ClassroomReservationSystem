import requests


class ApiClient:
    def __init__(self, base_url: str = "http://localhost:8000/api"):
        self.base_url = base_url
        self.token: str | None = None
        self.role: str | None = None
        self.name: str | None = None
        self.user_id: int | None = None

    def _request(self, method: str, path: str, **kwargs) -> dict | list | None:
        headers = kwargs.pop("headers", {})
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        resp = requests.request(method, f"{self.base_url}{path}", headers=headers, **kwargs)
        if resp.status_code == 204:
            return None
        resp.raise_for_status()
        return resp.json()

    def login(self, username: str, password: str) -> dict:
        data = self._request("POST", "/auth/login", json={"username": username, "password": password})
        self.token = data["access_token"]
        self.role = data["role"]
        self.name = data["name"]
        self.user_id = data["user_id"]
        return data

    def get_labs(self) -> list:
        return self._request("GET", "/labs/")

    def get_lab_availability(self, lab_id: int) -> dict:
        return self._request("GET", f"/labs/{lab_id}/availability")

    def create_reservation(self, lab_id: int, reserve_date: str, time_slot: str) -> dict:
        return self._request("POST", "/reservations/", json={
            "lab_id": lab_id,
            "reserve_date": reserve_date,
            "time_slot": time_slot,
        })

    def get_reservations(self, **filters) -> dict:
        params = {k: v for k, v in filters.items() if v is not None}
        return self._request("GET", "/reservations/", params=params)

    def cancel_reservation(self, reservation_id: int) -> dict:
        return self._request("PUT", f"/reservations/{reservation_id}/cancel")

    def approve_reservation(self, reservation_id: int, comment: str | None = None) -> dict:
        body = {}
        if comment:
            body["comment"] = comment
        return self._request("PUT", f"/reservations/{reservation_id}/approve", json=body)

    def reject_reservation(self, reservation_id: int, comment: str | None = None) -> dict:
        body = {}
        if comment:
            body["comment"] = comment
        return self._request("PUT", f"/reservations/{reservation_id}/reject", json=body)

    def get_users(self, role: str | None = None) -> dict:
        params = {}
        if role:
            params["role"] = role
        return self._request("GET", "/users/", params=params)

    def create_user(self, username: str, password: str, role: str, name: str) -> dict:
        return self._request("POST", "/users/", json={
            "username": username,
            "password": password,
            "role": role,
            "name": name,
        })

    def delete_user(self, user_id: int) -> None:
        self._request("DELETE", f"/users/{user_id}")

    def clear_all_reservations(self) -> None:
        self._request("DELETE", "/reservations/all")

    def delete_reservation(self, reservation_id: int) -> None:
        self._request("DELETE", f"/reservations/{reservation_id}")

    def update_lab(self, lab_id: int, capacity: int | None = None, description: str | None = None) -> dict:
        body = {}
        if capacity is not None:
            body["capacity"] = capacity
        if description is not None:
            body["description"] = description
        return self._request("PUT", f"/labs/{lab_id}", json=body)
