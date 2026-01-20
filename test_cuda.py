import torch


print(torch.cuda.is_available())
print(torch.cuda.current_device())
# print cuda version
print(torch.version.cuda)
# print cuda device number
print(torch.cuda.device_count())
print(torch.cuda.get_device_name(torch.cuda.current_device()))
