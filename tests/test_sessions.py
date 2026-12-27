"""验证真实任务树中的编辑与查看收尾，对原生进程边界使用替身。"""

import asyncio
import json
import shutil
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest
from app.config import ConfigCollection
from app.models.task import TaskItem, TaskScriptItem, TaskUserItem
from app.plugin.base.emulator import EmulatorControl
from app.plugin.base.game import DeviceHandle

from src_adapter import auto_proxy, config_session, manager
from src_adapter.config import SrcConfig, SrcUserConfig
from src_adapter.manager import SrcExpander


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", ["ScriptConfig", "ScriptView"])
@pytest.mark.parametrize("base", ["shared", "independent", "native"])
async def test_session_preserves_edits_only_in_its_owner(
    tmp_path, tmp_path_factory, monkeypatch, mode, base
):
    install = tmp_path_factory.mktemp("src-install")
    native = install / "config"
    native.mkdir(parents=True)
    (install / "src.exe").write_bytes(b"src")
    (native / "deploy.yaml").write_text("WebuiPort: 22267\n", encoding="utf-8")
    initial = {
        "Alas": {
            "Emulator": {"GameClient": "cloud_android"},
            "Error": {},
            "Optimization": {},
        },
        "Dungeon": {"PlannerTarget": {}},
    }
    (native / "src.json").write_text(json.dumps(initial), encoding="utf-8")
    scripts = ConfigCollection.build([SrcConfig])
    await scripts.activate()
    sid = scripts.add(SrcConfig, payload={"info": {"path": str(install)}})
    await scripts.commit()
    config = scripts[sid]
    uid = config.users.add(SrcUserConfig, payload={"info": {"mode": base}})
    await config.users.commit()
    root = TaskItem(info={"mode": mode})
    await root.activate()
    run_id = root.scripts.add(
        TaskScriptItem, payload={"info": {"script_id": str(sid), "script_type": "SRC"}}
    )
    await root.scripts.commit()
    script = root.scripts[run_id]
    target = "default" if base == "shared" else str(uid)
    script.users.add(TaskUserItem, payload={"info": {"user_id": target}})
    await script.users.commit()
    assert config.info.path == install
    expander = SrcExpander(script, config)
    opened = asyncio.Event()
    owner = "Default" if base == "shared" else str(uid)
    source = tmp_path / "data" / str(sid) / owner / "ConfigFile"
    shutil.copytree(native, source, dirs_exist_ok=True)
    (source / "origin.txt").write_text(owner, encoding="utf-8")

    observed_client = None

    async def open_gui(_self, _exe):
        nonlocal observed_client
        opened_config = json.loads((native / "src.json").read_text("utf-8"))
        observed_client = opened_config["Alas"]["Emulator"]["GameClient"]
        marker = native / "origin.txt"
        if base == "native":
            assert not marker.exists()
        else:
            assert marker.read_text("utf-8") == owner
        (native / "edit.txt").write_text("changed", encoding="utf-8")
        opened.set()

    monkeypatch.setattr(config_session.ProcessManager, "open_process", open_gui)
    for module in (config_session, manager):
        monkeypatch.setattr(module, "kill_src_processes", AsyncMock(return_value=True))
    expander.start()
    try:
        await asyncio.wait_for(opened.wait(), 5)
        pending = json.loads(
            (tmp_path / "data" / str(sid) / "Temp.ready").read_text("utf-8")
        )
        expect_managed = mode == "ScriptConfig" and base != "native"
        expect_native = mode == "ScriptConfig" and base == "native"
        assert pending["config_user_id"] == (owner if expect_managed else None)
        if base == "native":
            # 保留 GUI 已保存改动但任务尚未收尾时的真实日志，模拟下一次启动遇到的现场。
            run_data = tmp_path / "data" / str(sid)
            crashed = tmp_path / "crashed"
            shutil.copytree(run_data, crashed)
    finally:
        await expander.stop()
    assert expander.error is None
    assert observed_client == "cloud_android"
    assert (native / "edit.txt").exists() == expect_native
    assert json.loads((native / "src.json").read_text("utf-8")) == initial
    assert not (tmp_path / "data" / str(sid) / "Temp.ready").exists()
    assert not (native / "origin.txt").exists()
    assert (source / "edit.txt").exists() == expect_managed
    saved = json.loads((source / "src.json").read_text("utf-8"))
    assert saved["Alas"]["Emulator"]["GameClient"] == "cloud_android"
    if base == "native":
        shutil.copytree(crashed, run_data, dirs_exist_ok=True)
        (native / "edit.txt").write_text("saved by GUI before exit", encoding="utf-8")
        restarted = SrcExpander(script, config)
        try:
            assert await restarted.check() is None
            assert (native / "edit.txt").exists() == expect_native
            assert not (run_data / "Temp.ready").exists()
        finally:
            await restarted.finish()


@pytest.mark.parametrize("transition", ["ExitGame", "ExitEmulator"])
async def test_accounts_share_script_emulator(
    tmp_path_factory, monkeypatch, transition
):
    install = tmp_path_factory.mktemp("src-auto")
    (install / "src.exe").touch()
    scripts = ConfigCollection.build([SrcConfig])
    await scripts.activate()
    sid = scripts.add(
        SrcConfig,
        payload={
            "info": {"path": str(install)},
            "run": {"task_transition_method": transition},
        },
    )
    await scripts.commit()
    config = scripts[sid]
    root = TaskItem(info={"mode": "AutoProxy"})
    await root.activate()
    run_id = root.scripts.add(
        TaskScriptItem, payload={"info": {"script_id": str(sid), "script_type": "SRC"}}
    )
    await root.scripts.commit()
    script = root.scripts[run_id]
    for _ in range(2):
        uid = config.users.add(SrcUserConfig, payload={"info": {"enabled": True}})
        script.users.add(TaskUserItem, payload={"info": {"user_id": str(uid)}})
    await config.users.commit()
    await script.users.commit()

    assert "托管设置" in await SrcExpander(script, config).check()
    control = Mock(spec=EmulatorControl)
    control.resolve_device = Mock(return_value=Mock(emulator_type="mumu"))
    control.device_info = AsyncMock()
    device = DeviceHandle(control=control, ticket=Mock(), device_uid=uuid4())
    expander = SrcExpander(script, config, device=device)
    expander.src_installation_id = "fixture"
    expander.history = Mock()
    monkeypatch.setattr(auto_proxy, "kill_src_processes", AsyncMock(return_value=True))
    monkeypatch.setattr(auto_proxy.Notify, "send_notice", AsyncMock())
    monkeypatch.setattr(auto_proxy.Notify, "push_statistics_report", AsyncMock())

    async def run_account(worker):
        assert worker.device is device
        await worker._prepare_account()
        worker.check_result = "Pass"
        worker.src_log_monitor = AsyncMock()
        await worker._open_emulator()
        worker.run_book = True
        await worker.finish()

    monkeypatch.setattr(expander, "spawn", run_account)
    await expander.dispatch_users(tuple(script.users.values()))
    assert control.open.await_count == 2
    assert control.close.await_count == (2 if transition == "ExitEmulator" else 0)
    await expander.finish()
    assert control.close.await_count == (2 if transition == "ExitEmulator" else 1)
    for call in control.open.await_args_list + control.close.await_args_list:
        assert call.args[0] == device.device_uid
        assert call.kwargs["ticket"] is device.ticket
    control.unsubscribe_device.assert_not_called()


@pytest.mark.parametrize(
    ("base", "client", "server", "account", "expected"),
    [
        ("shared", "cloud_android", "CN-Official", "", "com.miHoYo.cloudgames.hkrpg"),
        (
            "independent",
            "cloud_android",
            "CN-Official",
            "",
            "com.miHoYo.cloudgames.hkrpg",
        ),
        ("native", "cloud_android", "CN-Official", "", "com.miHoYo.cloudgames.hkrpg"),
        ("independent", "cloud_android", "CN-Bilibili", "", "国服官服"),
        ("shared", "cloud_android", "CN-Official", "selected", "清空托管账号 ID"),
        ("native", "unknown", "CN-Official", "", "不支持的 SRC 客户端"),
        ("shared", "android", "CN-Official", "selected", "com.miHoYo.hkrpg"),
        ("independent", None, "CN-Bilibili", "", "com.miHoYo.hkrpg.bilibili"),
    ],
)
async def test_proxy_uses_client_from_its_config_source(
    tmp_path, tmp_path_factory, monkeypatch, base, client, server, account, expected
):
    install = tmp_path_factory.mktemp("src-client")
    (install / "src.exe").touch()
    live = install / "config"
    live.mkdir()
    (live / "deploy.yaml").write_text("WebuiPort: 22267\n", encoding="utf-8")
    initial = {
        "Alas": {
            "Emulator": {
                "GameClient": "android"
                if client == "cloud_android"
                else "cloud_android"
            },
            "Error": {},
            "Optimization": {},
        }
    }
    (live / "src.json").write_text(json.dumps(initial), encoding="utf-8")
    scripts = ConfigCollection.build([SrcConfig])
    await scripts.activate()
    sid = scripts.add(
        SrcConfig,
        payload={"info": {"path": str(install)}, "run": {"if_check_game_update": True}},
    )
    await scripts.commit()
    config = scripts[sid]
    uid = config.users.add(
        SrcUserConfig,
        payload={
            "info": {
                "mode": base,
                "id": account,
                "server": server,
                "if_quick_config": False,
            }
        },
    )
    await config.users.commit()
    root = TaskItem(info={"mode": "AutoProxy"})
    await root.activate()
    run_id = root.scripts.add(
        TaskScriptItem, payload={"info": {"script_id": str(sid), "script_type": "SRC"}}
    )
    await root.scripts.commit()
    script = root.scripts[run_id]
    user_id = script.users.add(TaskUserItem, payload={"info": {"user_id": str(uid)}})
    await script.users.commit()
    data = tmp_path / "data" / str(sid)
    owner = "Default" if base == "shared" else str(uid)
    source = data / "Temp" if base == "native" else data / owner / "ConfigFile"
    shutil.copytree(live, source)
    # 独立配置还可能使用 SRC 原生的自定义文件名。
    (source / "src.json").unlink()
    initial["Alas"]["Emulator"] = {"GameClient": client} if client is not None else {}
    filename = "custom.json" if base == "independent" else "src.json"
    (source / filename).write_text(json.dumps(initial), encoding="utf-8")

    control = Mock(spec=EmulatorControl)
    control.resolve_device = Mock(return_value=Mock(emulator_type="mumu"))
    control.device_info = AsyncMock(
        return_value=auto_proxy.DeviceInfo(
            "模拟器", auto_proxy.DeviceStatus.ONLINE, "127.0.0.1:5555"
        )
    )
    device = DeviceHandle(control=control, ticket=Mock(), device_uid=uuid4())
    expander = SrcExpander(script, config, device=device)
    expander.src_installation_id = manager.read_src_installation_id(install)
    worker = expander.build_worker(script.users[user_id], config.users[uid])
    monkeypatch.setattr(auto_proxy, "kill_src_processes", AsyncMock(return_value=True))
    monkeypatch.setattr(auto_proxy, "login", AsyncMock(return_value=True))
    monkeypatch.setattr(auto_proxy.Publisher, "send", AsyncMock())
    update = AsyncMock(return_value=True)
    monkeypatch.setattr(worker, "handle_game_update", update)

    # 实际走到 SRC 进程入口，避免拉起外部程序。
    class ReachedLaunch(Exception):
        pass

    launch = AsyncMock(side_effect=ReachedLaunch)
    monkeypatch.setattr(auto_proxy.ProcessManager, "open_process", launch)
    if not expected.startswith("com."):
        await worker.main_logic()
        assert expected in worker.check_result
        control.open.assert_not_awaited()
        launch.assert_not_awaited()
        update.assert_not_awaited()
        auto_proxy.login.assert_not_awaited()
        assert config.users[uid].info.id == account
        return
    with pytest.raises(ReachedLaunch):
        await worker.main_logic()
    control.open.assert_awaited_once_with(
        device.device_uid, expected, ticket=device.ticket
    )
    emu = json.loads((live / "src.json").read_text("utf-8"))["Alas"]["Emulator"]
    assert emu["GameClient"] == (client or "android")
    assert emu["PackageName"] == server
    assert emu["Serial"] == "127.0.0.1:5555"
    assert update.await_count == (0 if client == "cloud_android" else 1)
    assert auto_proxy.login.await_count == int(bool(account))
