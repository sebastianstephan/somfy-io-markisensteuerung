"""Relais der Markisensteuerung direkt schalten, ohne Home Assistant.

Nützlich bei der Inbetriebnahme, um Verkabelung, Izymo-Modus und Richtungen
zu prüfen. Der API-Schlüssel wird aus secrets.yaml gelesen.

Beispiele:
    python tools/relais_test.py aus 3000                  # 3 s ausfahren
    python tools/relais_test.py ein 3000 --host 192.168.1.50
"""

import argparse
import asyncio
from pathlib import Path

import yaml
from aioesphomeapi import APIClient

RELAIS = {"aus": "relais_ausfahren", "ein": "relais_einfahren"}


async def schalten(host: str, secrets: Path, relais: str, dauer_ms: int) -> None:
    key = yaml.safe_load(secrets.read_text())["api_key"]
    client = APIClient(host, 6053, None, noise_psk=key)
    await client.connect(login=True)
    try:
        entities, _ = await client.list_entities_services()
        keys = {e.object_id: e.key for e in entities}
        switch = keys[RELAIS[relais]]
        print(f"{RELAIS[relais]}: AN für {dauer_ms} ms")
        client.switch_command(switch, True)
        await asyncio.sleep(dauer_ms / 1000)
        client.switch_command(switch, False)
        print(f"{RELAIS[relais]}: AUS")
        await asyncio.sleep(0.3)
    finally:
        await client.disconnect()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("relais", choices=RELAIS, help="aus = ausfahren, ein = einfahren")
    parser.add_argument("dauer_ms", type=int, help="wie lange das Relais anzieht, in ms")
    parser.add_argument("--host", default="markise.local", help="IP oder Hostname des ESP")
    parser.add_argument(
        "--secrets",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "secrets.yaml",
        help="Pfad zur secrets.yaml",
    )
    args = parser.parse_args()
    asyncio.run(schalten(args.host, args.secrets, args.relais, args.dauer_ms))


if __name__ == "__main__":
    main()
