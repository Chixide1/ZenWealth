import os
import subprocess
import httpx
from dotenv import load_dotenv


def merge_env(existing_env: str, updates: dict[str, str]) -> str:
    env_dict: dict[str, str] = {}
    for line in existing_env.splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            env_dict[k] = v

    merged_dict = env_dict | updates
    return "".join(f"{k}={v}\n" for k, v in merged_dict.items())


def main() -> None:
    load_dotenv()
    compose_id = os.environ["COMPOSE_ID"]
    tf_output_name = "communication_service_connection_string"

    res = subprocess.run(
        ["terraform", "output", "-raw", tf_output_name],
        text=True,
        capture_output=True,
        check=True,
    )
    conn_str = res.stdout.strip()
    if not conn_str:
        raise RuntimeError(f"Terraform output '{tf_output_name}' was empty")

    if os.environ.get("GITHUB_ACTIONS") == "true":
        print(f"::add-mask::{conn_str}")

    with httpx.Client(
            headers={"x-api-key": os.environ["DOKPLOY_API_KEY"]},
            base_url=os.environ["DOKPLOY_BASE_URL"].rstrip("/"),
            timeout=30.0,
    ) as client:
        resp = client.get("/compose.one", params={"composeId": compose_id})
        resp.raise_for_status()

        app_env = resp.json().get("env")
        if not isinstance(app_env, str) or not app_env.strip():
            raise RuntimeError("Empty env returned from Dokploy; aborting update")

        merged_env = merge_env(app_env, {"ConnectionStrings__AzureCommunicationServices": conn_str})

        client.post(
            "/compose.update",
            json={"composeId": compose_id, "env": merged_env},
        ).raise_for_status()

        client.post(
            "/compose.deploy",
            json={"composeId": compose_id},
        ).raise_for_status()


if __name__ == "__main__":
    main()