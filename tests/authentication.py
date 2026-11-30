from fastapi.testclient import TestClient

from app.auth import OperatorConfig

OPERATOR_PASSWORD = "operator-password"
OPERATOR_CONFIG = OperatorConfig(
    password=OPERATOR_PASSWORD,
    session_secret="0123456789abcdef0123456789abcdef",
    secure_cookie=False,
)


def authenticate_operator(client: TestClient) -> None:
    client.app.state.operator_config = OPERATOR_CONFIG
    response = client.post(
        "/api/auth/login",
        json={"password": OPERATOR_PASSWORD},
    )
    if response.status_code != 200:
        raise AssertionError(
            f"Operator login failed with HTTP {response.status_code}: {response.text}"
        )
