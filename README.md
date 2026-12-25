# Latent Flow Matching

**潜空间流匹配**　·　[中文](#中文)　/　[English](#english)

用二维条件分布观察流匹配如何将噪声送到不同的目标区域。<br>
Follow a conditional flow as it transports noise toward two target regions.

## 运行与测试 · Run and test

在仓库根目录使用 Python 3.10+，默认示例仅依赖标准库。<br>
Run from the repository root with Python 3.10+. The default demo uses the standard library.

```sh
python flow.py --steps 24 --seeds 7 42
python -m unittest discover -v
```

## 中文

这个示例把图像潜变量简化成二维点。标签 `left` 和 `right` 分别对应一个已知中心的高斯分布，因此可以直接检查采样位置、离散程度和覆盖情况。

1. **构造路径**　从标准正态分布采样起点，从对应类别的分布独立采样终点。直线路径为 `x(t) = (1 − t)x₀ + tx₁`，监督信号为 `x₁ − x₀`。
2. **拟合速度**　对每个类别、时间步和坐标，使用最小二乘法拟合速度与当前位置的仿射关系。
3. **生成样本**　从一批新噪声出发，按显式欧拉法逐步更新位置。改变采样种子时保留同一组拟合参数。

**读输出**　`mean` 是样本质心，`spread` 是样本到质心的平均欧氏距离，`quadrants` 是以已知目标中心为原点时被占用的象限数。尝试把 `--steps` 从 24 改成 4，固定种子比较离散化影响。覆盖四个象限只是一项粗略检查，无法据此判断图像质量。示例没有图像编码器或解码器。

## English

Two conditional Gaussians stand in for image latents. The known centers for `left` and `right` provide a reference for checking location, dispersion and coverage.

1. Draw independent source and target samples. The straight path is `x(t) = (1 − t)x₀ + tx₁`, with target velocity `x₁ − x₀`.
2. Fit an affine function of position by least squares for each class, time step and coordinate.
3. Integrate new Gaussian samples with explicit Euler steps. The fitted field stays fixed across sampling seeds.

**Read the output**　`mean` gives the sample centroid. `spread` is the average distance to that centroid. `quadrants` counts occupied quadrants around the known target center. Reduce `--steps` from 24 to 4 and keep the seeds fixed to study discretization. Quadrant occupancy is a coarse 2D diagnostic. Image encoding, decoding and perceptual evaluation are outside this demo.

---

[源码 · Source](flow.py)　/　[测试 · Tests](test_flow.py)
