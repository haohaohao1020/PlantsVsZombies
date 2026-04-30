import sys
import traceback

try:
    from core import PlantVsZombies
    print("PlantVsZombies 导入成功")
    print("开始初始化游戏...")
    game = PlantVsZombies()
    print("游戏初始化成功")
except Exception as e:
    print(f"错误: {e}")
    traceback.print_exc()
    sys.exit(1)
