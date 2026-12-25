![Latent Flow Matching · 同一批 24 个起点分别沿左右两类速度场积分，图中呈现第一个坐标的变化。](assets/cover.svg)

# 潜空间流匹配 · 条件速度场与采样覆盖

[中文](#中文)　·　[English](#english)　·　[对照实验 / Experiment](#experiment)　·　[flow.py](flow.py)　·　[test_flow.py](test_flow.py)

**三个点云都覆盖四个象限，离散程度却相差明显。** 在二维合成分布上，用同一批起点比较 4、24 和 48 步欧拉积分，观察时间网格和积分步长对采样的共同影响。

All three point clouds occupy four quadrants. Their mean radii range from 0.275 to 0.428. A two-dimensional conditional flow makes that difference visible with fixed random draws.

![相同种子下，步数增加时点云逐渐散开，覆盖象限数保持为四。 At a fixed seed, the same four quadrants fill up at three different spreads.](assets/results.svg)

**图 1**　a–c 固定采样种子 7，比较左侧类别的 128 个合成样本。坐标以目标中心为原点，圆环半径 r 为样本到质心的平均距离。<br>
**Fig. 1**　a–c compare 128 synthetic left-class samples at seed 7. Coordinates are relative to the target center. Each radius r is the mean distance from the sample centroid.

**运行与测试 · Quick start**　Python 3.10+ · 标准库 · Standard library

```sh
python flow.py --steps 24 --seeds 7 42
python -m unittest discover -v
```

## 中文

### 让生成过程可以手算

用两个高斯分布代替高维图像潜变量。`left` 的目标中心为 `(−2, 0.5)`，`right` 为 `(2, −0.5)`，每个坐标的目标标准差都是 0.35。已知中心让我们能把生成位置的偏差和样本自身的离散程度分开看。

1. **构造监督信号。** 为每个类别的每个坐标独立采样 1,024 对起点与终点。起点来自标准正态分布，终点来自对应类别。直线路径 `x(t) = (1 − t)x₀ + tx₁` 的目标速度为 `x₁ − x₀`。
2. **按时间拟合。** [fit_axis()](flow.py) 在每个离散时刻用最小二乘拟合 `v(x) = ax + b`。斜率取位置和速度的协方差与位置方差之比。若位置方差接近零，就用平均速度作为常量。
3. **从新噪声出发。** 对每个坐标执行 `x ← x + v(x) / steps`。采样时只需当前位置、类别和该步的速度函数。

### 三个读数各自能说明什么

| 输出 | 参照点 | 要检查的问题 |
| --- | --- | --- |
| `mean` | 已知目标中心 | 生成的点云是否整体偏移 |
| `spread` | 生成样本自己的质心 | 平均半径是收缩了还是变宽了 |
| `quadrants` | 已知目标中心 | 是否至少有一个样本落入各象限 |

图中的十字线穿过目标中心，橙色圆环围绕样本质心。半径是平均欧氏距离，与单个坐标的标准差量纲相同、定义不同，不能直接拿 0.35 作为环的目标半径。

### 哪些变量保持不变

[测试](test_flow.py) 分别检查已知仿射速度、常量退化情形、种子复现和两种中心的区别。下方实验固定训练配对和初始噪声，步数改变时在相应时间网格上重新拟合速度函数，因此比较包含时间网格与积分步长的共同影响。二维结果只描述这组分布，未涉及图像解码或感知质量。

## English

### A flow small enough to inspect

Two Gaussian targets stand in for image latents. Their centers are `(−2, 0.5)` and `(2, −0.5)`, with per-axis standard deviation 0.35. The known centers let us distinguish displacement from dispersion.

1. Draw 1,024 independent source–target pairs per class and axis. The standard normal source follows the interpolation `x(t) = (1 − t)x₀ + tx₁` toward a class-specific target. Its supervised velocity is `x₁ − x₀`.
2. At each time step [fit_axis()](flow.py) estimates `v(x) = ax + b` by least squares. The slope is covariance divided by position variance. If that variance is negligible, the function returns a constant mean velocity.
3. Start fresh samples from noise and apply `x ← x + v(x) / steps` to each coordinate.

### Read the crosshairs and rings

The sample `mean` reveals displacement from the target. The crosshairs pass through the **target center**, which defines quadrant occupancy. Each orange ring is centered on the **sample centroid** and has radius `spread`, the mean Euclidean distance from that centroid. A radial distance and a per-axis standard deviation measure different properties.

### Controls and limits

The [tests](test_flow.py) check a known affine velocity, constant input, seed reproducibility and the two different reference centers. Changing the number of steps refits velocities on a new time grid using the same training draws. This comparison therefore reflects both the grid and the integration step size. The model covers two-dimensional geometry, with no image decoder or perceptual evaluation.

## Experiment

**固定训练种子 11 和采样种子 7，对同一类别改变时间步数。**

Hold the training draws and the 128 initial samples fixed. Compare the left class over four time grids.

在仓库根目录启动 Python，运行下方片段。输入均为合成样例。<br>
Run this snippet in a Python session from the repository root. All inputs are synthetic.

```python
from flow import CENTERS, fit, generate, summarize

for steps in (4, 12, 24, 48):
    field = fit(steps=steps, seed=11)
    points = generate(field, "left", count=128, seed=7)
    print(steps, summarize(points, CENTERS["left"]))
```

```text
4 {'mean': (-1.982, 0.502), 'spread': 0.275, 'quadrants': 4}
12 {'mean': (-1.98, 0.504), 'spread': 0.382, 'quadrants': 4}
24 {'mean': (-1.979, 0.505), 'spread': 0.412, 'quadrants': 4}
48 {'mean': (-1.979, 0.505), 'spread': 0.428, 'quadrants': 4}
```

四次的 `quadrants` 都等于 4，而 `spread` 从 0.275 增至 0.428。若只记录象限数，这组实验看起来会完全相同。

Quadrant occupancy stays at four throughout. The change in mean radius remains visible even after the coverage count saturates.

---

[方法图表 / Figure](assets/results.svg)　·　[实现 / Source](flow.py)　·　[测试 / Tests](test_flow.py)
