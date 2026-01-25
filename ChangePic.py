from PIL import Image
import os
import argparse
import sys
from pathlib import Path

class ImageConverter:
    """
    图片格式转换器
    支持的格式：JPG/JPEG, PNG, BMP, GIF, TIFF, WebP
    """
    
    # 支持的输入格式
    INPUT_FORMATS = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.tif', '.webp']
    
    # 支持的输出格式及其对应的PIL保存格式
    OUTPUT_FORMATS = {
        'jpg': 'JPEG',
        'jpeg': 'JPEG',
        'png': 'PNG',
        'bmp': 'BMP',
        'gif': 'GIF',
        'tiff': 'TIFF',
        'webp': 'WEBP'
    }
    
    @staticmethod
    def convert_image(input_path, output_path, quality=95, optimize=True):
        """
        转换单张图片
        
        参数:
            input_path: 输入图片路径
            output_path: 输出图片路径
            quality: 图片质量（1-100，仅对JPEG/WebP有效）
            optimize: 是否优化图片
        """
        try:
            # 验证输入文件是否存在
            if not os.path.exists(input_path):
                raise FileNotFoundError(f"输入文件不存在: {input_path}")
            
            # 打开图片
            with Image.open(input_path) as img:
                # 转换模式（如果需要）
                if img.mode in ('RGBA', 'LA') and output_path.lower().endswith(('.jpg', '.jpeg')):
                    # JPG不支持透明通道，转换为RGB
                    img = img.convert('RGB')
                elif img.mode == 'P' and 'transparency' in img.info:
                    # 处理带透明度的调色板模式
                    img = img.convert('RGBA')
                
                # 获取输出格式
                output_ext = Path(output_path).suffix.lower()[1:]  # 去除点号
                save_format = ImageConverter.OUTPUT_FORMATS.get(output_ext)
                
                if not save_format:
                    raise ValueError(f"不支持的输出格式: {output_ext}")
                
                # 保存参数
                save_kwargs = {'format': save_format}
                
                # 设置质量参数
                if save_format in ['JPEG', 'WEBP']:
                    save_kwargs['quality'] = quality
                if optimize:
                    save_kwargs['optimize'] = True
                
                # 对于WebP格式，可以设置更多参数
                if save_format == 'WEBP':
                    save_kwargs['method'] = 6  # 压缩方法 0-6，6为最佳质量
                
                # 保存图片
                img.save(output_path, **save_kwargs)
                
                # 获取转换前后信息
                input_size = os.path.getsize(input_path)
                output_size = os.path.getsize(output_path)
                
                print(f"✓ 转换成功: {input_path} -> {output_path}")
                print(f"  原始大小: {input_size/1024:.2f} KB")
                print(f"  转换后大小: {output_size/1024:.2f} KB")
                print(f"  压缩率: {(1 - output_size/input_size)*100:.1f}%")
                
                return True
                
        except Exception as e:
            print(f"✗ 转换失败: {input_path}")
            print(f"  错误信息: {str(e)}")
            return False
    
    @staticmethod
    def batch_convert(input_dir, output_dir, output_format, 
                     recursive=False, quality=95, overwrite=False):
        """
        批量转换图片
        
        参数:
            input_dir: 输入目录
            output_dir: 输出目录
            output_format: 输出格式（不含点号）
            recursive: 是否递归处理子目录
            quality: 图片质量
            overwrite: 是否覆盖已存在的文件
        """
        # 验证输出格式
        if output_format.lower() not in ImageConverter.OUTPUT_FORMATS:
            raise ValueError(f"不支持的输出格式: {output_format}")
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        # 获取输入文件列表
        input_files = []
        
        if recursive:
            # 递归获取所有文件
            for root, dirs, files in os.walk(input_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    if Path(file_path).suffix.lower() in ImageConverter.INPUT_FORMATS:
                        input_files.append(file_path)
        else:
            # 仅获取当前目录文件
            for file in os.listdir(input_dir):
                file_path = os.path.join(input_dir, file)
                if os.path.isfile(file_path) and \
                   Path(file_path).suffix.lower() in ImageConverter.INPUT_FORMATS:
                    input_files.append(file_path)
        
        print(f"找到 {len(input_files)} 个图片文件")
        
        # 转换每个文件
        success_count = 0
        for input_file in input_files:
            # 生成输出路径
            rel_path = os.path.relpath(input_file, input_dir)
            if recursive:
                # 保持目录结构
                output_file = os.path.join(output_dir, rel_path)
                output_dir_for_file = os.path.dirname(output_file)
                os.makedirs(output_dir_for_file, exist_ok=True)
            else:
                # 只在输出目录创建文件
                filename = Path(input_file).stem
                output_file = os.path.join(output_dir, f"{filename}.{output_format}")
            
            # 修改扩展名
            output_file = str(Path(output_file).with_suffix(f'.{output_format}'))
            
            # 检查是否已存在
            if not overwrite and os.path.exists(output_file):
                print(f"⚠ 跳过已存在的文件: {output_file}")
                continue
            
            # 转换图片
            if ImageConverter.convert_image(input_file, output_file, quality):
                success_count += 1
        
        print(f"\n批量转换完成！成功: {success_count}/{len(input_files)}")

def main():
    parser = argparse.ArgumentParser(description='图片格式转换工具')
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # 单文件转换命令
    single_parser = subparsers.add_parser('single', help='转换单张图片')
    single_parser.add_argument('input', help='输入图片路径')
    single_parser.add_argument('output', help='输出图片路径')
    single_parser.add_argument('--quality', '-q', type=int, default=95, 
                              help='图片质量 (1-100，默认: 95)')
    
    # 批量转换命令
    batch_parser = subparsers.add_parser('batch', help='批量转换图片')
    batch_parser.add_argument('input_dir', help='输入目录')
    batch_parser.add_argument('output_dir', help='输出目录')
    batch_parser.add_argument('format', help='输出格式 (jpg, png, webp, gif, bmp, tiff)')
    batch_parser.add_argument('--recursive', '-r', action='store_true',
                             help='递归处理子目录')
    batch_parser.add_argument('--quality', '-q', type=int, default=95,
                             help='图片质量 (1-100，默认: 95)')
    batch_parser.add_argument('--overwrite', '-o', action='store_true',
                             help='覆盖已存在的文件')
    
    # GUI模式
    gui_parser = subparsers.add_parser('gui', help='图形界面模式')
    
    args = parser.parse_args()
    
    converter = ImageConverter()
    
    if args.command == 'single':
        converter.convert_image(args.input, args.output, args.quality)
    
    elif args.command == 'batch':
        converter.batch_convert(
            args.input_dir, 
            args.output_dir, 
            args.format, 
            args.recursive, 
            args.quality, 
            args.overwrite
        )
    
    elif args.command == 'gui':
        # 启动图形界面
        start_gui()
    
    else:
        # 如果没有指定命令，显示交互式界面
        interactive_mode()

def interactive_mode():
    """交互式模式"""
    print("=" * 50)
    print("图片格式转换工具")
    print("=" * 50)
    
    while True:
        print("\n请选择操作:")
        print("1. 转换单张图片")
        print("2. 批量转换图片")
        print("3. 退出")
        
        choice = input("\n请输入选择 (1-3): ").strip()
        
        if choice == '1':
            input_path = input("请输入输入图片路径: ").strip()
            output_path = input("请输入输出图片路径: ").strip()
            quality = input("图片质量 (1-100，默认95): ").strip()
            quality = int(quality) if quality.isdigit() else 95
            
            if not os.path.exists(input_path):
                print("错误: 输入文件不存在！")
                continue
                
            ImageConverter().convert_image(input_path, output_path, quality)
            
        elif choice == '2':
            input_dir = input("请输入输入目录: ").strip()
            output_dir = input("请输入输出目录: ").strip()
            output_format = input("输出格式 (jpg/png/webp/gif/bmp/tiff): ").strip().lower()
            
            if not os.path.exists(input_dir):
                print("错误: 输入目录不存在！")
                continue
                
            recursive = input("是否递归处理子目录? (y/n, 默认n): ").strip().lower() == 'y'
            quality = input("图片质量 (1-100，默认95): ").strip()
            quality = int(quality) if quality.isdigit() else 95
            
            ImageConverter().batch_convert(input_dir, output_dir, output_format, recursive, quality)
            
        elif choice == '3':
            print("再见！")
            break
        
        else:
            print("无效的选择，请重新输入！")

def start_gui():
    """启动图形界面"""
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox, ttk
        from PIL import ImageTk
        
        class ImageConverterGUI:
            def __init__(self, root):
                self.root = root
                self.root.title("图片格式转换工具")
                self.root.geometry("600x500")
                
                self.setup_ui()
            
            def setup_ui(self):
                # 输入文件选择
                tk.Label(self.root, text="输入文件/目录:").grid(row=0, column=0, padx=10, pady=10, sticky='w')
                self.input_path = tk.Entry(self.root, width=50)
                self.input_path.grid(row=0, column=1, padx=10, pady=10)
                tk.Button(self.root, text="浏览...", command=self.browse_input).grid(row=0, column=2, padx=10, pady=10)
                
                # 输出目录选择
                tk.Label(self.root, text="输出目录:").grid(row=1, column=0, padx=10, pady=10, sticky='w')
                self.output_path = tk.Entry(self.root, width=50)
                self.output_path.grid(row=1, column=1, padx=10, pady=10)
                tk.Button(self.root, text="浏览...", command=self.browse_output).grid(row=1, column=2, padx=10, pady=10)
                
                # 输出格式选择
                tk.Label(self.root, text="输出格式:").grid(row=2, column=0, padx=10, pady=10, sticky='w')
                self.format_var = tk.StringVar(value='jpg')
                formats = ['jpg', 'png', 'webp', 'gif', 'bmp', 'tiff']
                self.format_menu = ttk.Combobox(self.root, textvariable=self.format_var, values=formats, width=47)
                self.format_menu.grid(row=2, column=1, padx=10, pady=10)
                
                # 质量设置
                tk.Label(self.root, text="图片质量 (1-100):").grid(row=3, column=0, padx=10, pady=10, sticky='w')
                self.quality_var = tk.IntVar(value=95)
                tk.Scale(self.root, from_=1, to=100, orient=tk.HORIZONTAL, variable=self.quality_var).grid(row=3, column=1, padx=10, pady=10, sticky='ew')
                
                # 选项
                self.recursive_var = tk.BooleanVar()
                tk.Checkbutton(self.root, text="递归处理子目录", variable=self.recursive_var).grid(row=4, column=1, padx=10, pady=5, sticky='w')
                
                self.overwrite_var = tk.BooleanVar()
                tk.Checkbutton(self.root, text="覆盖已存在的文件", variable=self.overwrite_var).grid(row=5, column=1, padx=10, pady=5, sticky='w')
                
                # 转换按钮
                tk.Button(self.root, text="开始转换", command=self.start_conversion, 
                         bg='green', fg='white', font=('Arial', 12)).grid(row=6, column=0, columnspan=3, pady=20)
                
                # 日志区域
                tk.Label(self.root, text="转换日志:").grid(row=7, column=0, padx=10, pady=10, sticky='w')
                self.log_text = tk.Text(self.root, height=10, width=70)
                self.log_text.grid(row=8, column=0, columnspan=3, padx=10, pady=10)
                
                # 添加滚动条
                scrollbar = tk.Scrollbar(self.root, command=self.log_text.yview)
                scrollbar.grid(row=8, column=3, sticky='ns')
                self.log_text.config(yscrollcommand=scrollbar.set)
            
            def browse_input(self):
                path = filedialog.askopenfilename(
                    title="选择图片文件",
                    filetypes=[
                        ("图片文件", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.webp"),
                        ("所有文件", "*.*")
                    ]
                )
                if path:
                    self.input_path.delete(0, tk.END)
                    self.input_path.insert(0, path)
            
            def browse_output(self):
                path = filedialog.askdirectory(title="选择输出目录")
                if path:
                    self.output_path.delete(0, tk.END)
                    self.output_path.insert(0, path)
            
            def log(self, message):
                self.log_text.insert(tk.END, message + "\n")
                self.log_text.see(tk.END)
                self.root.update()
            
            def start_conversion(self):
                input_path = self.input_path.get()
                output_dir = self.output_path.get()
                output_format = self.format_var.get()
                
                if not input_path or not output_dir:
                    messagebox.showerror("错误", "请输入输入路径和输出目录！")
                    return
                
                try:
                    if os.path.isfile(input_path):
                        # 单文件转换
                        filename = Path(input_path).stem
                        output_file = os.path.join(output_dir, f"{filename}.{output_format}")
                        ImageConverter().convert_image(input_path, output_file, self.quality_var.get())
                        self.log(f"转换完成: {output_file}")
                    else:
                        # 批量转换
                        ImageConverter().batch_convert(
                            input_path,
                            output_dir,
                            output_format,
                            self.recursive_var.get(),
                            self.quality_var.get(),
                            self.overwrite_var.get()
                        )
                        self.log("批量转换完成！")
                    
                    messagebox.showinfo("成功", "转换完成！")
                    
                except Exception as e:
                    messagebox.showerror("错误", f"转换失败: {str(e)}")
                    self.log(f"错误: {str(e)}")
        
        root = tk.Tk()
        app = ImageConverterGUI(root)
        root.mainloop()
        
    except ImportError as e:
        print("错误: 无法启动图形界面，请确保已安装tkinter")
        print("在Ubuntu/Debian上安装: sudo apt-get install python3-tk")
        print("在CentOS/RHEL上安装: sudo yum install python3-tkinter")
        print("在macOS上安装: brew install python-tk")
        print("或者使用命令行模式运行程序")

if __name__ == "__main__":
    # 安装依赖（如果需要）
    try:
        from PIL import Image
    except ImportError:
        print("检测到缺少依赖，正在安装Pillow...")
        import subprocess
        import sys
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pillow"])
        from PIL import Image
    
    # 运行主程序
    if len(sys.argv) > 1:
        main()
    else:
        interactive_mode()
