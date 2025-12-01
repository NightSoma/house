#!/usr/bin/env python3
import os
import random
from typing import Any


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


random.seed(42)

items: dict[int, dict[str, Any]] = {
    0: {
        "name": "бутилка",
        "description": "Пуста скляна бутилка",
        "id": 0,
        "hidden_score": 4,
        "player_know_ids": [],
    },
    1: {
        "name": "пістолет",
        "description": "Заряджений пістолет",
        "id": 1,
        "hidden_score": 6,
        "player_know_ids": [],
    },
    2: {
        "name": "мотузка",
        "description": "Довга міцна мотузка",
        "id": 2,
        "hidden_score": 8,
        "player_know_ids": [],
    },
    3: {
        "name": "аптечка",
        "description": "Для відновлення здоровя",
        "id": 3,
        "hidden_score": 3,
        "player_know_ids": [],
    },
}

rooms: dict[int, dict[str, Any]] = {
    0: {
        "name": "ванна",
        "description": "Ванна кімната",
        "id": 0,
        "player_ids": [0],
        "item_ids": [3],
        "connected_to_room_ids": [1, 2],
        "has_trap": False,
    },
    1: {
        "name": "вітальня",
        "description": "Вітальня",
        "id": 1,
        "player_ids": [1],
        "item_ids": [0],
        "connected_to_room_ids": [0, 2],
        "has_trap": False,
    },
    2: {
        "name": "гараж",
        "description": "Гараж",
        "id": 2,
        "player_ids": [],
        "item_ids": [2],
        "connected_to_room_ids": [0, 1],
        "has_trap": False,
    },
}


players: dict[int, dict[str, Any]] = {
    0: {
        "id": 0,
        "name": "Марко",
        "is_AI": False,
        "hidden_score": 6,
        "atack": 1,
        "perception": 4,
        "max_hp": 10,
        "hp": 10,
        "current_room_id": 0,
        "item_ids": [],
        "player_know_ids": [],
    },
    1: {
        "id": 1,
        "name": "Ворог 1",
        "is_AI": True,
        "hidden_score": 2,
        "atack": 1,
        "perception": 1,
        "max_hp": 15,
        "hp": 15,
        "current_room_id": 1,
        "item_ids": [1],
        "player_know_ids": [],
    },
}

world = {"rooms": rooms, "items": items, "players": players}


def search_room_execution(world: dict[str, Any], player: dict[str, Any]) -> str:
    current_room = world["rooms"][player["current_room_id"]]
    found_items: list[str] = []
    for item_id in current_room["item_ids"]:
        item = world["items"][item_id]

        if player["id"] in item["player_know_ids"]:
            continue

        chance = player["perception"] / (player["perception"] + item["hidden_score"])

        if chance > random.random():
            item["player_know_ids"].append(player["id"])
            found_items.append(item["name"])

    result = f"Знайшли предмети: {', '.join(found_items or ['ніякі'])}"

    found_players: list[str] = []
    for player_id in current_room["player_ids"]:
        if player_id == player["id"]:
            continue

        o_player = world["players"][player_id]

        if player["id"] in o_player["player_know_ids"]:
            continue

        chance = player["perception"] / (
            player["perception"] + o_player["hidden_score"]
        )

        if chance > random.random():
            o_player["player_know_ids"].append(player["id"])
            found_players.append(o_player["name"])

    result += f" і знайшли людей: {', '.join(found_players or ['ніяких'])}"
    return result


def move_to_room_execution(
    world: dict[str, Any], player: dict[str, Any], room_id: int
) -> str:
    current_room = world["rooms"][player["current_room_id"]]
    room_to_move = world["rooms"][room_id]

    player["current_room_id"] = room_to_move["id"]
    current_room["player_ids"].remove(player["id"])
    room_to_move["player_ids"].append(player["id"])

    player["player_know_ids"] = []

    if room_to_move["has_trap"]:
        trap_damage = 5
        player["hp"] = max(0, player["hp"] - trap_damage)
        room_to_move["has_trap"] = False

        if player["hp"] <= 0:
            return f"Перейшов у {room_to_move['name']} і попав в пастку насмерть"
        else:
            return f"Перейшов у {room_to_move['name']} і попав в пастку на {trap_damage} шкоди"

    return f"Перейшов у {room_to_move['name']}"


def pick_up_execution(
    world: dict[str, Any], player: dict[str, Any], item_id: int
) -> str:
    current_room = world["rooms"][player["current_room_id"]]

    item = world["items"][item_id]

    item["player_know_ids"] = []
    current_room["item_ids"].remove(item_id)
    player["item_ids"].append(item_id)

    return f"Предмет {item['name']} взято"


def attack_execution(
    world: dict[str, Any], player: dict[str, Any], target_id: int
) -> str:
    target_player = world["players"][target_id]
    noticed_message = ""
    if target_id not in player["player_know_ids"]:
        if random.random() < (target_player["perception"] * 3) / (
            target_player["perception"] * 3 + player["hidden_score"]
        ):
            player["player_know_ids"].append(target_id)
            noticed_message = ", і помітив атакуючого"
    before_hp = target_player["hp"]

    damage = player["atack"]

    for item_id in player["item_ids"]:
        if item_id == 1:
            damage += 5
        if item_id == 0:
            damage += 1

    target_player["hp"] = max(0, target_player["hp"] - damage)

    real_damage = before_hp - target_player["hp"]

    if target_player["hp"] <= 0:
        return f"{target_player['name']} is DEAD"

    return (
        f"{player['name']} атакував {target_player['name']} на {real_damage} шкоди! У {target_player['name']} залишилось: {target_player['hp']}"
        + noticed_message
    )


def set_trap_execution(world: dict[str, Any], player: dict[str, Any]) -> str:
    current_room = world["rooms"][player["current_room_id"]]
    player["item_ids"].remove(2)
    current_room["has_trap"] = True

    return "Пастка закладена, мотузка використана"


def medkit_execution(world: dict[str, Any], player: dict[str, Any]) -> str:
    player["hp"] = player["max_hp"]

    return f"{player['name']} вилікувався на {player['max_hp']} з {player['hp']}"


def revil_visible_items_in_room(
    world: dict[str, Any], player: dict[str, Any]
) -> list[int]:
    current_room = world["rooms"][player["current_room_id"]]

    visible_items_id: list[int] = []

    for item_id in current_room["item_ids"]:
        item = world["items"][item_id]

        if player["id"] in item["player_know_ids"]:
            visible_items_id.append(item["id"])

    return visible_items_id


def revil_visible_players_in_room(
    world: dict[str, Any], player: dict[str, Any]
) -> list[int]:
    current_room = world["rooms"][player["current_room_id"]]

    visible_players_id: list[int] = []

    for player_id in current_room["player_ids"]:
        if player_id == player["id"]:
            continue

        o_player = world["players"][player_id]

        if player["id"] in o_player["player_know_ids"]:
            visible_players_id.append(o_player["id"])

    return visible_players_id


def filtered_input(allowed_input: list[str]) -> str:
    key = ""

    while key not in allowed_input:
        key = input("> ")

    return key


while True:
    count_alive: list[dict[str, Any]] = []
    for player_id, player in world["players"].items():
        if player["hp"] > 0:
            count_alive.append(player)

    if len(count_alive) == 1:
        print(f"КІНЕЦЬ ГРИ. Переможець: {count_alive[0]['name']}")
        break

    for uid, player in players.items():
        if player["hp"] <= 0:
            continue

        clear_screen()
        print(f"{player['name']}'s turn")

        print(rooms[player["current_room_id"]]["description"])
        print("")

        visible_item_ids = revil_visible_items_in_room(world, player)
        if len(visible_item_ids) == 0:
            print("Нема видимих предметів у кімнаті")
        else:
            print("Ти бачиш наступні предмети в кімнаті:")
            for item_id in visible_item_ids:
                print(world["items"][item_id]["name"])

        visible_player_ids = revil_visible_players_in_room(world, player)
        if len(visible_player_ids) == 0:
            print("Нема видимих людей у кімнаті")
        else:
            print("Ти бачиш наступних людей в кімнаті:")
            for player_id in visible_player_ids:
                _player = world["players"][player_id]
                print(f"{_player['name']} (HP: {_player['hp']}/{_player['max_hp']})")

        print("\n---")
        print("Стан гравця:")
        print(f"HP: {player['hp']}/{player['max_hp']}")
        print("Інентар гравця")
        if len(player["item_ids"]) == 0:
            print("Пусто")
        else:
            for item_id in player["item_ids"]:
                print(world["items"][item_id]["name"])
        print("\n============")

        options: list[dict[str, Any]] = []

        priority = random.randint(0, 5)
        options.append(
            {
                "text": "Обшукати кімнату"
                + (f"({priority})" if player["is_AI"] else ""),
                "func": search_room_execution,
                "args": [world, player],
                "AI_priority": priority,
            }
        )

        current_room = world["rooms"][player["current_room_id"]]
        for room_id in current_room["connected_to_room_ids"]:
            priority = 1

            if 0 in world["rooms"][room_id]["player_ids"]:
                priority = 4

            options.append(
                {
                    "text": f"Перейти в {world['rooms'][room_id]['name']}"
                    + (f"({priority})" if player["is_AI"] else ""),
                    "func": move_to_room_execution,
                    "args": [
                        world,
                        player,
                        room_id,
                    ],
                    "AI_priority": priority,
                }
            )

        for target_id in visible_player_ids:
            priority = 9
            options.append(
                {
                    "text": f"Атакувати {world['players'][target_id]['name']}"
                    + (f"({priority})" if player["is_AI"] else ""),
                    "func": attack_execution,
                    "args": [world, player, target_id],
                    "AI_priority": priority,
                }
            )

        for item_id in visible_item_ids:
            priority = 2
            options.append(
                {
                    "text": f"Підібрати {world['items'][item_id]['name']}"
                    + (f"({priority})" if player["is_AI"] else ""),
                    "func": pick_up_execution,
                    "args": [
                        world,
                        player,
                        item_id,
                    ],
                    "AI_priority": priority,
                }
            )

        if 3 in player["item_ids"]:
            item = world["items"][3]
            priority = 2 if player["hp"] / player["max_hp"] < 0.6 else 10
            options.append(
                {
                    "text": f"Полікуй себе [Використовуючи {item['name']}]"
                    + (f"({priority})" if player["is_AI"] else ""),
                    "func": medkit_execution,
                    "args": [world, player],
                    "AI_priority": priority,
                }
            )

        if 2 in player["item_ids"]:
            priority = 2
            item = world["items"][2]
            options.append(
                {
                    "text": f"Заклади пастку [Використовуючи {item['name']}]"
                    + (f"({priority})" if player["is_AI"] else ""),
                    "func": set_trap_execution,
                    "args": [world, player],
                    "AI_priority": priority,
                }
            )

        print("Доступні дії:")
        for i, option in enumerate(options):
            print(f"{i + 1}. {option['text']}")

        if player["is_AI"]:
            max_prioriry_keys = []
            max_priority = -1
            for i, option in enumerate(options):
                curr_key = str(i + 1)
                if max_priority < option["AI_priority"]:
                    max_prioriry_keys = [curr_key]
                    max_priority = option["AI_priority"]
                elif max_priority == option["AI_priority"]:
                    max_prioriry_keys.append(curr_key)

            key = random.choice(max_prioriry_keys)
        else:
            key = filtered_input([str(i + 1) for i in range(0, len(options))])

        choice = int(key) - 1
        selected_option = options[choice]
        result = selected_option["func"](*selected_option["args"])
        print(f"Вибрана дія {key}: {options[choice]['text']}")
        print("\nРезультат: " + result)
        input("\nНажміть щось щоб продовжити...")

print("<<GAME CODE ENDED>>")
