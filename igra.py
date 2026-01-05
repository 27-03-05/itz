import json
import hashlib
import pickle
from datetime import datetime
from typing import Optional, List, Dict, Tuple
from enum import Enum
from random import randint, choice
from dataclasses import dataclass, asdict
from abc import ABC, abstractmethod
import os


# ==================== ХЕШИРОВАНИЕ ПАРОЛЕЙ ====================
def hash_password(password: str) -> str:
    """Хеширование пароля"""
    return hashlib.sha256(password.encode()).hexdigest()


# ==================== СИСТЕМА АВТОРИЗАЦИИ ====================
class UserManager:
    """Менеджер пользователей"""
    
    USERS_FILE = "users.json"
    
    def __init__(self):
        self.users = self.load_users()
        self.current_user: Optional['User'] = None
    
    def load_users(self) -> Dict:
        """Загрузить пользователей из файла"""
        if os.path.exists(self.USERS_FILE):
            with open(self.USERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def save_users(self) -> None:
        """Сохранить пользователей в файл"""
        with open(self.USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.users, f, ensure_ascii=False, indent=2)
    
    def register(self, username: str, password: str) -> bool:
        """Регистрация нового пользователя"""
        if username in self.users:
            return False
        
        self.users[username] = {
            'password_hash': hash_password(password),
            'created_at': datetime.now().isoformat(),
            'game_data': None
        }
        self.save_users()
        return True
    
    def login(self, username: str, password: str) -> bool:
        """Вход пользователя"""
        if username not in self.users:
            return False
        
        if self.users[username]['password_hash'] != hash_password(password):
            return False
        
        # Загружаем игровые данные
        game_data = self.users[username].get('game_data')
        if game_data:
            self.current_user = User.deserialize(game_data, username)
        else:
            self.current_user = User(username)
        
        return True
    
    def save_current_user(self) -> None:
        """Сохранить текущего пользователя"""
        if self.current_user:
            self.users[self.current_user.username]['game_data'] = self.current_user.serialize()
            self.save_users()
    
    def logout(self) -> None:
        """Выход пользователя"""
        if self.current_user:
            self.save_current_user()
            self.current_user = None


# ==================== ИГРОВЫЕ КЛАССЫ ====================
class Role(Enum):
    """Роли героев"""
    CARRY = "Керри"
    MID = "Мид"
    OFFLANE = "Оффлейн"
    SUPPORT = "Саппорт"
    HARD_SUPPORT = "Хард саппорт"


class Attribute(Enum):
    """Основные атрибуты"""
    STRENGTH = "Сила"
    AGILITY = "Ловкость"
    INTELLIGENCE = "Интеллект"


class Rarity(Enum):
    """Редкость артефактов"""
    COMMON = "Обычный"
    UNCOMMON = "Необычный"
    RARE = "Редкий"
    EPIC = "Эпический"
    LEGENDARY = "Легендарный"


@dataclass
class Artifact:
    """Артефакт (предмет)"""
    name: str
    rarity: Rarity
    strength_bonus: int = 0
    agility_bonus: int = 0
    intelligence_bonus: int = 0
    health_bonus: int = 0
    mana_bonus: int = 0
    damage_bonus: int = 0
    
    @property
    def value(self) -> int:
        """Стоимость артефакта"""
        values = {
            Rarity.COMMON: 500,
            Rarity.UNCOMMON: 1000,
            Rarity.RARE: 2000,
            Rarity.EPIC: 4000,
            Rarity.LEGENDARY: 8000
        }
        return values[self.rarity]
    
    @staticmethod
    def generate_random(hero_level: int) -> 'Artifact':
        """Сгенерировать случайный артефакт"""
        rarities = [
            (Rarity.COMMON, 40),
            (Rarity.UNCOMMON, 30),
            (Rarity.RARE, 20),
            (Rarity.EPIC, 8),
            (Rarity.LEGENDARY, 2)
        ]
        
        # Выбор редкости
        total = sum(w for _, w in rarities)
        r = randint(1, total)
        current = 0
        chosen_rarity = Rarity.COMMON
        
        for rarity, weight in rarities:
            current += weight
            if r <= current:
                chosen_rarity = rarity
                break
        
        # Генерация бонусов
        base_bonus = hero_level * 2
        mult = {
            Rarity.COMMON: 1,
            Rarity.UNCOMMON: 1.5,
            Rarity.RARE: 2,
            Rarity.EPIC: 3,
            Rarity.LEGENDARY: 5
        }[chosen_rarity]
        
        bonus = int(base_bonus * mult)
        
        # Создание артефакта
        artifact_names = {
            Rarity.COMMON: ["Стальной меч", "Деревянный щит", "Кожаный доспех"],
            Rarity.UNCOMMON: ["Меч дракона", "Щит паладина", "Мантия мага"],
            Rarity.RARE: ["Клинок теней", "Щит Атласа", "Одеяние Архимага"],
            Rarity.EPIC: ["Экскалибур", "Эгида", "Мантия Феникса"],
            Rarity.LEGENDARY: ["Меч тысячи истин", "Щит богов", "Плащ бессмертия"]
        }
        
        name = choice(artifact_names[chosen_rarity])
        
        # Распределение бонусов
        artifact = Artifact(name, chosen_rarity)
        
        # Случайные бонусы
        stats = ['strength', 'agility', 'intelligence', 'health', 'mana', 'damage']
        num_stats = randint(2, 4)
        
        for _ in range(num_stats):
            stat = choice(stats)
            stat_bonus = randint(bonus // 2, bonus)
            
            if stat == 'strength':
                artifact.strength_bonus = stat_bonus
            elif stat == 'agility':
                artifact.agility_bonus = stat_bonus
            elif stat == 'intelligence':
                artifact.intelligence_bonus = stat_bonus
            elif stat == 'health':
                artifact.health_bonus = stat_bonus
            elif stat == 'mana':
                artifact.mana_bonus = stat_bonus
            elif stat == 'damage':
                artifact.damage_bonus = stat_bonus
        
        return artifact
    
    def __str__(self) -> str:
        bonuses = []
        if self.strength_bonus: bonuses.append(f"Сила +{self.strength_bonus}")
        if self.agility_bonus: bonuses.append(f"Ловкость +{self.agility_bonus}")
        if self.intelligence_bonus: bonuses.append(f"Интеллект +{self.intelligence_bonus}")
        if self.health_bonus: bonuses.append(f"Здоровье +{self.health_bonus}")
        if self.mana_bonus: bonuses.append(f"Мана +{self.mana_bonus}")
        if self.damage_bonus: bonuses.append(f"Урон +{self.damage_bonus}")
        
        return f"{self.name} [{self.rarity.value}] ({', '.join(bonuses)})"


@dataclass
class Ability:
    """Способность героя"""
    name: str
    damage: int
    mana_cost: int
    cooldown: int
    description: str


class Hero(ABC):
    """Абстрактный класс героя"""
    
    def __init__(self, name: str, health: int, mana: int, base_damage: int, 
                 attribute: Attribute, role: Role):
        self.name: str = name
        self._health: int = health
        self._max_health: int = health
        self._mana: int = mana
        self._max_mana: int = mana
        self.base_damage: int = base_damage
        self.attribute: Attribute = attribute
        self.role: Role = role
        self.level: int = 1
        self.experience: int = 0
        self.gold: int = 600
        self._abilities: List[Ability] = []
        self._artifacts: List[Artifact] = []
        self._is_alive: bool = True
    
    @property
    def health(self) -> int:
        return self._health
    
    @health.setter
    def health(self, value: int) -> None:
        self._health = max(0, min(value, self._max_health + sum(a.health_bonus for a in self._artifacts)))
        if self._health == 0:
            self._is_alive = False
    
    @property
    def mana(self) -> int:
        return self._mana
    
    @mana.setter
    def mana(self, value: int) -> None:
        max_mana = self._max_mana + sum(a.mana_bonus for a in self._artifacts)
        self._mana = max(0, min(value, max_mana))
    
    def add_experience(self, exp: int) -> str:
        """Добавить опыт"""
        self.experience += exp
        result = []
        
        while self.experience >= self.level * 100:
            self.experience -= self.level * 100
            result.append(self.level_up())
        
        return "\n".join(result) if result else f"{self.name} получил {exp} опыта"
    
    @abstractmethod
    def level_up(self) -> str:
        pass
    
    def add_artifact(self, artifact: Artifact) -> str:
        """Добавить артефакт"""
        self._artifacts.append(artifact)
        self.health = self.health  # Обновляем с учетом бонусов
        self.mana = self.mana
        return f"{self.name} получил артефакт: {artifact}"
    
    def get_total_stats(self) -> Dict[str, int]:
        """Получить общую статистику с артефактами"""
        return {
            'health': self._max_health + sum(a.health_bonus for a in self._artifacts),
            'mana': self._max_mana + sum(a.mana_bonus for a in self._artifacts),
            'damage': self.base_damage + sum(a.damage_bonus for a in self._artifacts)
        }
    
    def attack(self, target: 'Hero') -> str:
        """Атаковать другого героя"""
        if not self._is_alive:
            return f"{self.name} мертв!"
        
        damage = self.base_damage + self.calculate_attribute_bonus() + sum(a.damage_bonus for a in self._artifacts)
        target.take_damage(damage)
        return f"{self.name} атакует {target.name} на {damage} урона!"
    
    def calculate_attribute_bonus(self) -> int:
        return self.level * 2
    
    def take_damage(self, damage: int) -> None:
        self.health -= damage
    
    def serialize(self) -> Dict:
        """Сериализация для сохранения"""
        return {
            'name': self.name,
            'health': self._health,
            'max_health': self._max_health,
            'mana': self._mana,
            'max_mana': self._max_mana,
            'base_damage': self.base_damage,
            'attribute': self.attribute.value,
            'role': self.role.value,
            'level': self.level,
            'experience': self.experience,
            'gold': self.gold,
            'artifacts': [
                {
                    'name': a.name,
                    'rarity': a.rarity.value,
                    'strength_bonus': a.strength_bonus,
                    'agility_bonus': a.agility_bonus,
                    'intelligence_bonus': a.intelligence_bonus,
                    'health_bonus': a.health_bonus,
                    'mana_bonus': a.mana_bonus,
                    'damage_bonus': a.damage_bonus
                }
                for a in self._artifacts
            ],
            'type': self.__class__.__name__
        }
    
    @classmethod
    def deserialize(cls, data: Dict) -> 'Hero':
        """Десериализация из сохранения"""
        hero_classes = {
            'StrengthHero': StrengthHero,
            'AgilityHero': AgilityHero,
            'IntelligenceHero': IntelligenceHero
        }
        
        hero_class = hero_classes[data['type']]
        attribute = Attribute(data['attribute'])
        role = Role(data['role'])
        
        hero = hero_class(data['name'], role)
        hero._health = data['health']
        hero._max_health = data['max_health']
        hero._mana = data['mana']
        hero._max_mana = data['max_mana']
        hero.base_damage = data['base_damage']
        hero.level = data['level']
        hero.experience = data['experience']
        hero.gold = data['gold']
        
        # Восстанавливаем артефакты
        for art_data in data['artifacts']:
            artifact = Artifact(
                name=art_data['name'],
                rarity=Rarity(art_data['rarity']),
                strength_bonus=art_data['strength_bonus'],
                agility_bonus=art_data['agility_bonus'],
                intelligence_bonus=art_data['intelligence_bonus'],
                health_bonus=art_data['health_bonus'],
                mana_bonus=art_data['mana_bonus'],
                damage_bonus=art_data['damage_bonus']
            )
            hero._artifacts.append(artifact)
        
        return hero
    
    def __str__(self) -> str:
        status = "ЖИВ" if self._is_alive else "МЕРТВ"
        total = self.get_total_stats()
        artifacts_str = "\n".join(f"  - {a}" for a in self._artifacts)
        
        return (f"{self.name} [{self.role.value}] ({self.attribute.value})\n"
                f"Уровень: {self.level} | Опыт: {self.experience}/{(self.level * 100)}\n"
                f"Здоровье: {self.health}/{total['health']} | Мана: {self.mana}/{total['mana']}\n"
                f"Урон: {self.base_damage} (+{sum(a.damage_bonus for a in self._artifacts)})\n"
                f"Золото: {self.gold} | Статус: {status}\n"
                f"Артефакты ({len(self._artifacts)}):\n{artifacts_str if self._artifacts else '  Нет артефактов'}")


class StrengthHero(Hero):
    def __init__(self, name: str, role: Role):
        super().__init__(name, 700, 200, 60, Attribute.STRENGTH, role)
    
    def level_up(self) -> str:
        self.level += 1
        self._max_health += 50
        self.health = self._max_health
        self.base_damage += 4
        return f"{self.name} повысил уровень до {self.level}! +50 к макс. здоровью"


class AgilityHero(Hero):
    def __init__(self, name: str, role: Role):
        super().__init__(name, 550, 250, 55, Attribute.AGILITY, role)
    
    def level_up(self) -> str:
        self.level += 1
        self.base_damage += 5
        self._max_mana += 20
        self.mana = self._max_mana
        return f"{self.name} повысил уровень до {self.level}! +5 к урону"


class IntelligenceHero(Hero):
    def __init__(self, name: str, role: Role):
        super().__init__(name, 500, 350, 50, Attribute.INTELLIGENCE, role)
    
    def level_up(self) -> str:
        self.level += 1
        self._max_mana += 40
        self.mana = self._max_mana
        self.base_damage += 3
        return f"{self.name} повысил уровень до {self.level}! +40 к макс. мане"


class Team:
    """Команда героев"""
    def __init__(self, name: str):
        self.name: str = name
        self.heroes: List[Hero] = []
        self.kills: int = 0
        self.victories: int = 0
    
    def add_hero(self, hero: Hero) -> None:
        self.heroes.append(hero)
    
    def get_alive_heroes(self) -> List[Hero]:
        return [h for h in self.heroes if h.health > 0]
    
    def is_defeated(self) -> bool:
        return len(self.get_alive_heroes()) == 0
    
    def reward_victory(self) -> str:
        """Награда за победу"""
        self.victories += 1
        result = [f"Команда {self.name} одержала победу! (+{self.victories})"]
        
        for hero in self.heroes:
            if hero.health > 0:
                # Награда за победу
                exp_reward = 100 * self.victories
                gold_reward = 500 * self.victories
                
                result.append(hero.add_experience(exp_reward))
                hero.gold += gold_reward
                
                # Шанс получить артефакт (30%)
                if randint(1, 100) <= 30:
                    artifact = Artifact.generate_random(hero.level)
                    result.append(hero.add_artifact(artifact))
        
        return "\n".join(result)
    
    def serialize(self) -> Dict:
        return {
            'name': self.name,
            'heroes': [h.serialize() for h in self.heroes],
            'kills': self.kills,
            'victories': self.victories
        }
    
    @classmethod
    def deserialize(cls, data: Dict) -> 'Team':
        team = cls(data['name'])
        team.kills = data['kills']
        team.victories = data['victories']
        
        for hero_data in data['heroes']:
            hero = Hero.deserialize(hero_data)
            team.heroes.append(hero)
        
        return team
    
    def __str__(self) -> str:
        alive = len(self.get_alive_heroes())
        return f"Команда {self.name} | Побед: {self.victories} | Убийств: {self.kills} | Героев в живых: {alive}/{len(self.heroes)}"


class User:
    """Пользователь игры"""
    def __init__(self, username: str):
        self.username: str = username
        self.teams: Dict[str, Team] = {}
        self.inventory: List[Artifact] = []
        self.created_at: datetime = datetime.now()
    
    def create_team(self, name: str) -> Team:
        team = Team(name)
        self.teams[name] = team
        return team
    
    def serialize(self) -> Dict:
        return {
            'username': self.username,
            'teams': {name: team.serialize() for name, team in self.teams.items()},
            'inventory': [
                {
                    'name': a.name,
                    'rarity': a.rarity.value,
                    'strength_bonus': a.strength_bonus,
                    'agility_bonus': a.agility_bonus,
                    'intelligence_bonus': a.intelligence_bonus,
                    'health_bonus': a.health_bonus,
                    'mana_bonus': a.mana_bonus,
                    'damage_bonus': a.damage_bonus
                }
                for a in self.inventory
            ],
            'created_at': self.created_at.isoformat()
        }
    
    @classmethod
    def deserialize(cls, data: Dict, username: str) -> 'User':
        user = cls(username)
        user.created_at = datetime.fromisoformat(data['created_at'])
        
        # Восстанавливаем команды
        for team_name, team_data in data['teams'].items():
            team = Team.deserialize(team_data)
            user.teams[team_name] = team
        
        # Восстанавливаем инвентарь
        for art_data in data.get('inventory', []):
            artifact = Artifact(
                name=art_data['name'],
                rarity=Rarity(art_data['rarity']),
                strength_bonus=art_data['strength_bonus'],
                agility_bonus=art_data['agility_bonus'],
                intelligence_bonus=art_data['intelligence_bonus'],
                health_bonus=art_data['health_bonus'],
                mana_bonus=art_data['mana_bonus'],
                damage_bonus=art_data['damage_bonus']
            )
            user.inventory.append(artifact)
        
        return user


class Game:
    """Игровая система"""
    def __init__(self, user_manager: UserManager):
        self.user_manager = user_manager
        self.current_round: int = 1
    
    def team_fight(self, team1_name: str, team2_name: str) -> str:
        """Бой между командами"""
        user = self.user_manager.current_user
        if not user:
            return "Нет активного пользователя!"
        
        team1 = user.teams.get(team1_name)
        team2 = user.teams.get(team2_name)
        
        if not team1 or not team2:
            return "Одна из команд не найдена!"
        
        alive1 = team1.get_alive_heroes()
        alive2 = team2.get_alive_heroes()
        
        if not alive1 or not alive2:
            return "Одна из команд уже мертва!"
        
        result = [f"\n=== Раунд {self.current_round} ==="]
        
        # Атака команды 1
        for hero in alive1[:]:
            if not alive2:
                break
            
            target = choice(alive2)
            result.append(hero.attack(target))
            
            if target.health <= 0:
                team1.kills += 1
                result.append(f"⚔️ {target.name} убит!")
                alive2.remove(target)
        
        # Атака команды 2
        for hero in alive2[:]:
            if not alive1:
                break
            
            target = choice(alive1)
            result.append(hero.attack(target))
            
            if target.health <= 0:
                team2.kills += 1
                result.append(f"⚔️ {target.name} убит!")
                alive1.remove(target)
        
        self.current_round += 1
        
        # Проверяем победителя
        winner = None
        if team1.is_defeated():
            winner = team2
        elif team2.is_defeated():
            winner = team1
        
        if winner:
            result.append(f"\n🎉 Победила команда {winner.name}!")
            result.append(winner.reward_victory())
            # Автоматическое сохранение после победы
            self.user_manager.save_current_user()
        
        return "\n".join(result)


# ==================== ИНТЕРФЕЙС ====================
def main_menu():
    """Главное меню игры"""
    user_manager = UserManager()
    game = Game(user_manager)
    
    while True:
        print("\n" + "="*50)
        print("🎮 DOTA 2 SIMULATOR с системой сохранения")
        print("="*50)
        
        if user_manager.current_user:
            print(f"👤 Текущий пользователь: {user_manager.current_user.username}")
            print("1. Создать команду")
            print("2. Создать героя")
            print("3. Начать бой")
            print("4. Показать мои команды")
            print("5. Выйти из аккаунта")
            print("6. Удалить аккаунт")
            print("7. Выйти из игры")
        else:
            print("1. Регистрация")
            print("2. Вход")
            print("3. Выйти")
        
        choice = input("\nВыберите действие: ")
        
        if not user_manager.current_user:
            # Меню без авторизации
            if choice == "1":
                username = input("Введите имя пользователя: ")
                password = input("Введите пароль: ")
                if user_manager.register(username, password):
                    print("✅ Регистрация успешна!")
                else:
                    print("❌ Имя пользователя уже занято!")
            
            elif choice == "2":
                username = input("Введите имя пользователя: ")
                password = input("Введите пароль: ")
                if user_manager.login(username, password):
                    print(f"✅ Добро пожаловать, {username}!")
                    # Создаем демо-команды для новых пользователей
                    if not user_manager.current_user.teams:
                        create_demo_teams(user_manager.current_user)
                else:
                    print("❌ Неверное имя пользователя или пароль!")
            
            elif choice == "3":
                print("👋 До свидания!")
                break
        
        else:
            # Меню с авторизацией
            user = user_manager.current_user
            
            if choice == "1":
                team_name = input("Введите название команды: ")
                if team_name not in user.teams:
                    user.create_team(team_name)
                    print(f"✅ Команда '{team_name}' создана!")
                else:
                    print("❌ Команда с таким именем уже существует!")
            
            elif choice == "2":
                if not user.teams:
                    print("❌ Сначала создайте команду!")
                    continue
                
                print("Доступные команды:")
                for name in user.teams:
                    print(f"  - {name}")
                
                team_name = input("Введите название команды: ")
                if team_name not in user.teams:
                    print("❌ Команда не найдена!")
                    continue
                
                hero_name = input("Введите имя героя: ")
                print("Выберите класс:")
                print("1. Сила")
                print("2. Ловкость")
                print("3. Интеллект")
                
                class_choice = input("Выберите класс (1-3): ")
                print("Выберите роль:")
                for i, role in enumerate(Role, 1):
                    print(f"{i}. {role.value}")
                
                role_choice = input("Выберите роль (1-5): ")
                
                try:
                    role = list(Role)[int(role_choice)-1]
                    
                    if class_choice == "1":
                        hero = StrengthHero(hero_name, role)
                    elif class_choice == "2":
                        hero = AgilityHero(hero_name, role)
                    elif class_choice == "3":
                        hero = IntelligenceHero(hero_name, role)
                    else:
                        print("❌ Неверный выбор класса!")
                        continue
                    
                    user.teams[team_name].add_hero(hero)
                    print(f"✅ Герой {hero_name} создан и добавлен в команду {team_name}!")
                
                except (ValueError, IndexError):
                    print("❌ Неверный ввод!")
            
            elif choice == "3":
                if len(user.teams) < 2:
                    print("❌ Нужно хотя бы 2 команды для боя!")
                    continue
                
                print("Доступные команды:")
                for name in user.teams:
                    print(f"  - {name}")
                
                team1 = input("Введите название первой команды: ")
                team2 = input("Введите название второй команды: ")
                
                if team1 not in user.teams or team2 not in user.teams:
                    print("❌ Одна из команд не найдена!")
                    continue
                
                print(game.team_fight(team1, team2))
            
            elif choice == "4":
                if not user.teams:
                    print("У вас пока нет команд!")
                else:
                    for team_name, team in user.teams.items():
                        print(f"\n{'='*40}")
                        print(team)
                        print(f"{'='*40}")
                        for hero in team.heroes:
                            print(f"\n{hero}")
            
            elif choice == "5":
                user_manager.logout()
                print("✅ Вы вышли из аккаунта!")
            
            elif choice == "6":
                confirm = input("⚠️ Вы уверены? Все данные будут удалены! (да/нет): ")
                if confirm.lower() == 'да':
                    del user_manager.users[user.username]
                    user_manager.save_users()
                    user_manager.current_user = None
                    print("✅ Аккаунт удален!")
            
            elif choice == "7":
                user_manager.logout()
                print("👋 До свидания!")
                break


def create_demo_teams(user: User):
    """Создать демо-команды для нового пользователя"""
    # Команда Radiant
    radiant = user.create_team("Radiant")
    
    axe = StrengthHero("Axe", Role.OFFLANE)
    axe.gold = 1000
    radiant.add_hero(axe)
    
    sniper = AgilityHero("Sniper", Role.CARRY)
    sniper.gold = 800
    radiant.add_hero(sniper)
    
    # Команда Dire
    dire = user.create_team("Dire")
    
    pudge = StrengthHero("Pudge", Role.OFFLANE)
    pudge.gold = 900
    dire.add_hero(pudge)
    
    phantom = AgilityHero("Phantom Assassin", Role.CARRY)
    phantom.gold = 700
    dire.add_hero(phantom)


if __name__ == "__main__":
    main_menu()