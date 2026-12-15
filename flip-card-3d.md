# CSS 3D 翻转卡片练习

打开 `flip-card-3d.html` 就能玩：移动鼠标卡片会倾斜并带高光，点卡片或按钮翻面。

## 这课学到的立体感四件套

1. `perspective`：给父容器加“镜头距离”，旋转才有近大远小。
2. `transform-style: preserve-3d`：让正反面活在同一个 3D 空间，不被压平。
3. `backface-visibility: hidden`：一面转到背面时自动藏起来。
4. 背面预先 `rotateY(180deg)`，翻过来时才正对看的人。

## 另外两个小技巧

- 分层做动画：外层 `.tilt` 管鼠标倾斜，内层 `.card` 管翻面，
  两层分开就不会互相覆盖 `transform`。
- `translateZ` 把文字抬离卡面，倾斜时有层次感；
  高光用 CSS 变量 `--mx/--my` 跟随鼠标。
- 尊重 `prefers-reduced-motion`：系统开了减少动态效果就关动画；
  按钮带 `aria-pressed`，键盘也能操作。

## 测试

`python3 -m unittest test_flip_card.py -v` 检查关键结构都在；
JS 部分另外用 `node --check` 验过语法。
