# fsshbot

建立於[fsshclient](https://github.com/littlecommandcat/fsshclient)、[fssaclient](https://github.com/littlecommandcat/fssaclient)及[Discordpy-Music](https://github.com/littlecommandcat/Discordpy-Music)的自動化機器人

## 設置

`.env.example` 自行替換配置成 `.env`
```ini
TOKEN=yourdiscordbottoken
ANNOUNCE_CHANNEL=yourchannelid
KBOOK_CHANNEL=yourchannelid
DYNAMIC_CHANNEL=yourchannelid
TYPHOON_CHANNEL=yourchannelid
TASKS_CHANNEL=yourchannelid
SOLUTION_CHANNEL=yourchannelid
STATUS_CHANNEL=yourchannelid
AFK_CHANNEL=yourchannelid

# 可選
PROXY=https://yourproxy

# 已棄用Music player
# MUSIC_CHANNEL=yourchannelid
# LAVALINK_HOST=https://yourhost
# LAVALINK_PORT=443
# LAVALINK_PASSWORD=yourpassword
```

`status_data.json.example` 自行替換配置成 `status_data.json`
```json
{
    "貓貓電腦": {
        "url": "http://127.0.0.1",                                    // 請求確認
        "author": "comand_cat",
        "method": "GET",                                              // 請求方法
        "public_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",  // 按鈕連結
        "allowed_status": [404, 405],                                 // 許可狀態(預設2xx, 3xx, 4xx等)
        "status": {
            "on": {
                "message": "貓貓的電腦已經上線了"                       // 上線訊息
            },
            "off": {
                "message": "貓貓的電腦掛了"                             // 下線訊息
            }
        }
    }
}
```
`ANNOUNCE_CHANNEL` 及 `KBOOK_CHANNEL` 兩個頻道皆須為論壇頻道，`AFK_CHANNEL` 及 `DYNAMIC_CHANNEL` 則須為語音頻道(未提及則為一般訊息頻道)。

## 安裝

安裝相關套件
```bash
pip install -r requirements.txt
```

## 功能

- 抓取校網的公告並發送貼文

- 抓取K書中心公告並發送貼文

- 透過Proxy隱藏自己的IP

- 動態語音頻道創見與刪除

- 自動提醒的通知排程

- 解題頻道自動創建solution討論

- ~~無限循環播放校歌(可使用Lavalink或Nodelink)~~ (已移除)

- 自動確認其他系統的狀態(每15分鐘)

- 陪人掛語音的功能

## 測試

`test.py`進行測試[fsshclient](https://github.com/littlecommandcat/fsshclient)