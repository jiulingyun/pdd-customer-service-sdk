"""
Playwright 浏览器检测和自动安装工具
用于检查 Playwright Chromium 浏览器是否已安装，如未安装则自动下载
"""
import os
import sys
import subprocess
import logging
from pathlib import Path


def check_and_install_playwright(logger: logging.Logger = None) -> bool:
    """
    检查并自动安装 Playwright 浏览器
    确保必要的目录存在，并在需要时自动下载 Chromium 浏览器
    
    Args:
        logger: 日志记录器实例，如果为 None 则使用标准输出
        
    Returns:
        bool: True 表示浏览器已就绪，False 表示需要重启程序
    """
    if logger is None:
        logger = logging.getLogger(__name__)
    
    ms_playwright_dir = os.path.join(os.getcwd(), "ms-playwright")
    data_dir = os.path.join(os.getcwd(), "data")

    # 创建必要的目录
    try:
        os.makedirs(ms_playwright_dir, exist_ok=True)
        os.makedirs(data_dir, exist_ok=True)
        logger.debug(f"目录检查完成: {ms_playwright_dir}, {data_dir}")
    except Exception as e:
        logger.error(f"创建目录失败: {str(e)}")
        print(f"❌ 错误：无法创建必要目录 - {str(e)}")
        sys.exit(1)

    # 检查 Playwright 浏览器是否已安装
    playwright_installed = _check_playwright_installed(ms_playwright_dir, logger)

    if not playwright_installed:
        _install_playwright_browser(ms_playwright_dir, logger)
        return False  # 需要重启程序
    else:
        logger.debug("Playwright 浏览器检查通过")
        return True


def _check_playwright_installed(ms_playwright_dir: str, logger: logging.Logger) -> bool:
    """
    检查 Playwright 浏览器是否已安装
    
    Args:
        ms_playwright_dir: Playwright 浏览器安装目录
        logger: 日志记录器
        
    Returns:
        bool: True 表示已安装，False 表示未安装
    """
    if not os.path.exists(ms_playwright_dir):
        return False
    
    if not os.listdir(ms_playwright_dir):
        return False
    
    # 检查是否存在 chromium 目录
    chromium_dirs = [d for d in os.listdir(ms_playwright_dir) if d.startswith('chromium-')]
    if chromium_dirs:
        logger.info(f"检测到已安装的 Chromium: {chromium_dirs[0]}")
        return True
    
    return False


def _install_playwright_browser(ms_playwright_dir: str, logger: logging.Logger) -> None:
    """
    安装 Playwright Chromium 浏览器
    
    Args:
        ms_playwright_dir: Playwright 浏览器安装目录
        logger: 日志记录器
    """
    print("\n" + "="*60)
    print("🔍 检测到 Playwright 浏览器未安装")
    print("="*60)
    print("📦 正在准备下载 Chromium 浏览器...")
    print(f"📁 安装路径: {ms_playwright_dir}")
    print("⏳ 这可能需要几分钟时间，请耐心等待...")
    print("="*60 + "\n")

    # 设置环境变量
    os_env = os.environ.copy()
    os_env["PLAYWRIGHT_BROWSERS_PATH"] = ms_playwright_dir
    
    try:
        # 执行安装命令
        logger.info("开始安装 Playwright Chromium 浏览器")
        result = subprocess.run(
            ["playwright", "install", "chromium"],
            env=os_env,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='ignore'
        )
        
        if result.returncode != 0:
            _handle_install_failure(ms_playwright_dir, result.stderr, logger)
        
        print("\n✅ Chromium 浏览器安装成功！")
        print("🎉 请重新运行程序启动服务")
        logger.info("Playwright Chromium 浏览器安装完成")
        sys.exit(0)
        
    except FileNotFoundError:
        _handle_playwright_not_found(logger)
    except Exception as e:
        print(f"\n❌ 安装过程中发生异常: {str(e)}")
        logger.error(f"Playwright 安装异常: {str(e)}", exc_info=True)
        sys.exit(1)


def _handle_install_failure(ms_playwright_dir: str, error_msg: str, logger: logging.Logger) -> None:
    """
    处理安装失败的情况
    
    Args:
        ms_playwright_dir: Playwright 浏览器安装目录
        error_msg: 错误信息
        logger: 日志记录器
    """
    print("\n❌ 浏览器下载失败！")
    print(f"错误信息: {error_msg}")
    print("\n💡 可能的解决方案：")
    print("1. 检查网络连接是否正常")
    print("2. 尝试使用 VPN 或代理")
    print("3. 手动安装浏览器：")
    print(f"   playwright install chromium --with-deps")
    print(f"   并设置环境变量 PLAYWRIGHT_BROWSERS_PATH={ms_playwright_dir}")
    print(f"\n📁 浏览器安装目录: {ms_playwright_dir}")
    logger.error(f"Playwright 安装失败: {error_msg}")
    sys.exit(1)


def _handle_playwright_not_found(logger: logging.Logger) -> None:
    """
    处理 playwright 命令未找到的情况
    
    Args:
        logger: 日志记录器
    """
    print("\n❌ 错误：未找到 playwright 命令")
    print("\n💡 解决方案：")
    print("1. 确保已安装 playwright 包：")
    print("   pip install playwright")
    print("2. 确保虚拟环境已激活")
    print("3. 检查 PATH 环境变量")
    logger.error("playwright 命令未找到，请检查安装")
    sys.exit(1)


def get_playwright_browser_path() -> Path:
    """
    获取 Playwright 浏览器安装路径
    
    Returns:
        Path: 浏览器安装目录的路径对象
    """
    return Path(os.getcwd()) / "ms-playwright"


def get_chromium_executable_path() -> Path:
    """
    获取 Chromium 可执行文件路径
    
    Returns:
        Path: Chromium 可执行文件的路径对象
        
    Raises:
        FileNotFoundError: 如果未找到 Chromium 可执行文件
    """
    ms_playwright_dir = get_playwright_browser_path()
    
    # 查找 chromium 目录
    if ms_playwright_dir.exists():
        chromium_dirs = [d for d in ms_playwright_dir.iterdir() 
                        if d.is_dir() and d.name.startswith('chromium-')]
        if chromium_dirs:
            # 返回第一个找到的 chromium 可执行文件路径
            chromium_exe = chromium_dirs[0] / "chrome-win" / "chrome.exe"
            if chromium_exe.exists():
                return chromium_exe
    
    raise FileNotFoundError("未找到 Chromium 可执行文件，请先安装浏览器")


if __name__ == "__main__":
    # 测试代码
    logging.basicConfig(
        level=logging.DEBUG,
        format='[%(asctime)s] %(levelname)s @ %(name)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    test_logger = logging.getLogger("playwright_checker_test")
    
    print("开始检查 Playwright 浏览器...")
    result = check_and_install_playwright(test_logger)
    
    if result:
        print("✅ Playwright 浏览器检查完成")
        try:
            exe_path = get_chromium_executable_path()
            print(f"📁 Chromium 路径: {exe_path}")
        except FileNotFoundError as e:
            print(f"⚠️  警告: {str(e)}")

