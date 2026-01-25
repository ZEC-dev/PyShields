# 图片格式转换工具

一个功能强大的Python图片格式转换工具，支持多种图片格式的互转，提供命令行、交互式和图形界面三种使用方式。

## ✨ 功能特性

- ✅ **支持多种格式**: JPG/JPEG, PNG, BMP, GIF, TIFF, WebP
- ✅ **三种使用模式**: 命令行、交互式、图形界面
- ✅ **批量处理**: 支持整个目录的批量转换
- ✅ **递归处理**: 可递归处理子目录中的所有图片
- ✅ **质量调节**: 支持输出质量参数设置（1-100）
- ✅ **透明通道处理**: 自动处理RGBA到RGB的转换
- ✅ **目录结构保持**: 批量转换时可保持原始目录结构
- ✅ **进度显示**: 实时显示转换进度和压缩率
- ✅ **错误处理**: 完善的错误处理和提示机制

## 📋 系统要求

- Python 3.6+
- Pillow 库（图像处理库）

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install pillow
```

### 2. 下载程序

下载 `image_converter.py` 文件到本地，或者从代码库中获取完整程序。

## 📖 使用方法

### 模式一：命令行模式

#### 单文件转换
```bash
# 基本用法
python image_converter.py single input.jpg output.png

# 设置质量参数
python image_converter.py single input.png output.jpg --quality 90

# 转换为WebP格式
python image_converter.py single input.jpg output.webp -q 80
```

#### 批量转换
```bash
# 转换整个目录（不包含子目录）
python image_converter.py batch ./input_dir ./output_dir png

# 递归处理子目录
python image_converter.py batch ./input_dir ./output_dir jpg -r

# 设置质量并覆盖已存在文件
python image_converter.py batch ./input_dir ./output_dir webp -r -q 85 -o
```

#### 命令行参数说明
```text
single 命令:
  input      输入图片路径
  output     输出图片路径
  -q, --quality  图片质量 (1-100, 默认: 95)

batch 命令:
  input_dir  输入目录路径
  output_dir 输出目录路径
  format     输出格式 (jpg, png, webp, gif, bmp, tiff)
  -r, --recursive  递归处理子目录
  -q, --quality    图片质量 (1-100, 默认: 95)
  -o, --overwrite  覆盖已存在的文件

gui 命令:
  启动图形界面模式
```

### 模式二：交互式模式
直接运行程序（不带参数）进入交互式界面：

```bash
python image_converter.py
```

交互式界面提供以下选项：
1. **转换单张图片** - 输入单个文件路径进行转换
2. **批量转换图片** - 输入目录路径进行批量转换
3. **退出** - 退出程序

### 模式三：图形界面模式
```bash
python image_converter.py gui
```

图形界面提供：
- 文件/目录浏览选择
- 格式选择下拉菜单
- 质量调节滑块
- 选项复选框
- 转换日志显示

**注意**: 如果提示缺少tkinter，请根据系统安装：
- Ubuntu/Debian: `sudo apt-get install python3-tk`
- CentOS/RHEL: `sudo yum install python3-tkinter`
- macOS: `brew install python-tk`

## 🛠️ 核心类说明

### `ImageConverter` 类

主要方法：

| 方法 | 描述 |
|------|------|
| `convert_image()` | 转换单张图片 |
| `batch_convert()` | 批量转换图片 |

**支持的格式对应关系：**
```python
OUTPUT_FORMATS = {
    'jpg': 'JPEG',   # JPEG格式
    'jpeg': 'JPEG',  # JPEG格式
    'png': 'PNG',    # PNG格式（支持透明）
    'bmp': 'BMP',    # BMP格式（无压缩）
    'gif': 'GIF',    # GIF格式（支持动画）
    'tiff': 'TIFF',  # TIFF格式（高质量）
    'webp': 'WEBP'   # WebP格式（现代格式）
}
```

## ⚙️ 高级配置

### 自定义转换参数
在代码中可以调整以下参数：

```python
# WebP转换参数（方法0-6，6为最佳质量）
save_kwargs['method'] = 6

# 是否优化图片
save_kwargs['optimize'] = True

# 透明通道处理
if img.mode in ('RGBA', 'LA') and output_path.lower().endswith(('.jpg', '.jpeg')):
    img = img.convert('RGB')  # JPG不支持透明通道
```

### 扩展支持格式
如需添加新格式支持，可以修改：

```python
INPUT_FORMATS = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.tif', '.webp']
OUTPUT_FORMATS = {
    '新格式': 'PIL_FORMAT_NAME'
}
```

## 📝 使用示例

### 示例1：将目录中所有PNG转换为JPG
```bash
python image_converter.py batch ./photos ./converted jpg -r -q 90
```

### 示例2：创建WebP版本以优化网站图片
```bash
python image_converter.py batch ./website_images ./optimized webp -r -q 85
```

### 示例3：转换单个高保真图片
```bash
python image_converter.py single high_quality.tiff high_quality.png -q 100
```

## ⚠️ 注意事项

1. **格式限制**:
   - JPG格式不支持透明通道，转换时会自动填充白色背景
   - GIF动画在转换时会保持第一帧（Pillow限制）
   - 某些特殊格式可能需要额外处理

2. **性能建议**:
   - 批量处理大量图片时建议分批进行
   - 高质量设置会增加处理时间和文件大小
   - WebP格式通常能提供更好的压缩率

3. **文件安全**:
   - 默认不覆盖已存在文件（使用 `-o` 参数覆盖）
   - 转换前建议备份原始文件
   - 建议在测试目录中先尝试转换

## 🔧 故障排除

| 问题 | 解决方案 |
|------|----------|
| "ModuleNotFoundError: No module named 'PIL'" | 运行 `pip install pillow` |
| "无法启动图形界面" | 安装tkinter：`sudo apt-get install python3-tk` |
| "转换后图片质量差" | 提高 `-q` 参数值（默认95） |
| "透明背景变黑/白" | PNG转JPG时，透明区域会自动填充白色 |
| "批量转换速度慢" | 减少同时处理的图片数量，或降低质量参数 |

## 📊 格式对比

| 格式 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| **JPG** | 高压缩率，广泛支持 | 有损压缩，不支持透明 | 照片、网页图像 |
| **PNG** | 无损压缩，支持透明 | 文件较大 | 图标、截图、透明图像 |
| **WebP** | 高质量压缩，现代格式 | 旧浏览器支持有限 | 网页优化、现代应用 |
| **GIF** | 支持动画，广泛支持 | 颜色有限（256色） | 简单动画、表情包 |
| **BMP** | 无压缩，高质量 | 文件非常大 | 图像处理中间格式 |
| **TIFF** | 专业级，支持图层 | 文件巨大，兼容性差 | 印刷、专业摄影 |

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进这个项目：

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- 感谢 [Pillow](https://python-pillow.org/) 项目提供的强大图像处理功能
- 感谢所有贡献者和用户的反馈

## 📞 支持与反馈

如果在使用过程中遇到问题或有建议：

1. 查看本文档的"故障排除"部分
2. 创建 GitHub Issue
3. 检查程序输出的错误信息

---

**提示**: 首次运行时，程序会自动检测并尝试安装所需的Pillow库。
