"""测试用的扩展检查：用公开的 ctx.image_path 找每个图片的文件，找不到时报 TS02，说明里写出找的路径。"""


def check_image_files(ctx):
    for image in ctx.doc.images:
        path = ctx.image_path(image)
        if not path.is_file():
            ctx.issue(image.line, f'找不到图片文件 {path.as_posix()}', image.path)


def register(api):
    api.add_check('TS02', check_image_files, '图片文件在', params={})
