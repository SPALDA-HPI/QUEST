"""Tests for the optional satellite-only Firecracker dataset image."""

import copy
from types import SimpleNamespace
import unittest

import celestial.types
from celestial.config import Config, MachineConfig
from celestial.proto_util import make_init_request
from celestial.zip_serializer import _init_from_str, _init_to_str


def valid_config() -> dict:
    """Return one minimal constellation with a ground station."""
    return {
        "bbox": [-90.0, -180.0, 90.0, 180.0],
        "resolution": 5,
        "duration": 60,
        "network_params": {
            "bandwidth_kbits": 10_000,
            "min_elevation": 25.0,
            "ground_station_connection_type": "all",
        },
        "compute_params": {
            "vcpu_count": 1,
            "mem_size_mib": 128,
            "disk_size_mib": 1,
            "kernel": "vmlinux",
            "rootfs": "stream.img",
        },
        "shell": [
            {
                "planes": 1,
                "sats": 1,
                "altitude_km": 550,
                "inclination": 53.0,
                "arc_of_ascending_nodes": 360.0,
                "eccentricity": 0.0,
            }
        ],
        "ground_station": [
            {"name": "ground", "lat": 52.5, "long": 13.3}
        ],
    }


class DataImageConfigTest(unittest.TestCase):
    """Keep dataset attachment explicit, safe, and satellite-only."""

    def test_satellite_data_image_is_not_applied_to_ground(self) -> None:
        text_config = valid_config()
        text_config["satellite_data_image"] = "dataset.img"

        config = Config(text_config)

        self.assertEqual(config.shells[0].machine_config.data_image, "dataset.img")
        self.assertIsNone(config.ground_stations[0].machine_config.data_image)

    def test_missing_satellite_data_image_preserves_legacy_configuration(self) -> None:
        config = Config(valid_config())

        self.assertIsNone(config.shells[0].machine_config.data_image)
        self.assertIsNone(config.ground_stations[0].machine_config.data_image)

    def test_satellite_data_image_rejects_unsafe_names(self) -> None:
        for unsafe_name in ("", "datasets/dataset.img", "../dataset.img", "data,set.img"):
            with self.subTest(unsafe_name=unsafe_name):
                text_config = copy.deepcopy(valid_config())
                text_config["satellite_data_image"] = unsafe_name

                with self.assertRaises(ValueError):
                    Config(text_config)


class DataImageSerializationTest(unittest.TestCase):
    """Cover old/new satgen records and the gRPC initialization request."""

    def test_old_init_record_has_no_data_image(self) -> None:
        legacy = "1,2,,1,128,32,vmlinux,stream.img,quiet|debug"

        _, machine = _init_from_str(legacy)

        self.assertIsNone(machine.data_image)

    def test_new_init_record_round_trips_data_image(self) -> None:
        machine_id = celestial.types.MachineID(1, 2)
        machine = MachineConfig(
            1, 128, 32, "vmlinux", "stream.img", ["quiet"], "dataset.img"
        )

        restored_id, restored = _init_from_str(_init_to_str(machine_id, machine))

        self.assertEqual(restored_id, machine_id)
        self.assertEqual(restored.data_image, "dataset.img")

    def test_init_record_line_ending_is_not_part_of_data_image(self) -> None:
        satellite = "1,2,,1,128,32,vmlinux,stream.img,quiet,dataset.img\n"
        ground = "0,0,ground,1,256,8192,vmlinux,stream.img,quiet,\n"

        _, satellite_config = _init_from_str(satellite)
        _, ground_config = _init_from_str(ground)

        self.assertEqual(satellite_config.data_image, "dataset.img")
        self.assertIsNone(ground_config.data_image)

    def test_init_request_propagates_data_image(self) -> None:
        host = SimpleNamespace(
            num=0,
            peer_public_key="public",
            peer_listen_addr="127.0.0.1:1969",
        )
        machine = MachineConfig(
            1, 128, 32, "vmlinux", "stream.img", [], "dataset.img"
        )

        request = make_init_request(
            [host],
            {0: [(celestial.types.MachineID(1, 0), machine)]},
        )

        self.assertEqual(request.machines[0].config.data_image, "dataset.img")


if __name__ == "__main__":
    unittest.main()
