# pyrefly: ignore [missing-import]
import paddle


def main():
    print("Paddle:", paddle.__version__)
    print("CUDA:", paddle.is_compiled_with_cuda())
    print("Device:", paddle.device.get_device())

    x = paddle.randn([2000, 2000])
    y = paddle.randn([2000, 2000])

    z = paddle.matmul(x, y)

    print("Tensor device:", z.place)
    print("GPU test: OK")


if __name__ == "__main__":
    main()