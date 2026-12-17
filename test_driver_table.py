from danh_ba_tai_xe import DriverTable


def test_hash_respects_character_order():
    table = DriverTable(16)
    assert table._index("TX1001") == 4
    assert table._index("TX1010") == 2


def test_hash_uses_full_capacity():
    table = DriverTable(16)
    assert table._index("TX1005") == 8


def test_missing_code_returns_default():
    table = DriverTable(16)
    assert table.get("TX9999") is None
    assert table.get("TX9999", "không có") == "không có"


def test_put_updates_existing_driver():
    table = DriverTable(16)
    table.put("TX1001", "An")
    table.put("TX1001", "An Nguyễn")
    assert table.get("TX1001") == "An Nguyễn"
    assert table._size == 1


def test_sample_scenario_output_values():
    table = DriverTable(16)
    codes = ["TX1001", "TX1002", "TX1003", "TX1004", "TX1005", "TX1006",
             "TX1010", "TX1100", "TX2001", "TX1020", "TX1200", "TX2100"]
    for number, code in enumerate(codes, 1):
        table.put(code, "Tài xế %d" % number)

    assert table._size == 12
    assert (table._index("TX1001"), table._index("TX1010"),
            table._index("TX2100")) == (4, 2, 3)
    assert table.used_buckets() == 9
    assert table.longest_bucket() == 2
    assert table.get("TX2100") == "Tài xế 12"
    assert table.get("TX9999", "không có") == "không có"
