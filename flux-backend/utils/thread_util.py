import asyncio
import concurrent.futures
from typing import List, Callable, Any
from functools import partial

class ThreadUtil:
    @staticmethod
    async def run_in_thread_pool(func: Callable, *args, **kwargs) -> Any:
        """
        在线程池中运行同步函数
        
        Args:
            func: 要执行的同步函数
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            函数执行结果
        """
        loop = asyncio.get_event_loop()
        with concurrent.futures.ThreadPoolExecutor() as pool:
            return await loop.run_in_executor(pool, partial(func, *args, **kwargs))

    @staticmethod
    async def run_tasks_in_thread_pool(func: Callable, tasks: List[tuple]) -> List[Any]:
        """
        在线程池中并行运行多个任务
        
        Args:
            func: 要执行的同步函数
            tasks: 任务参数列表，每个元素是一个元组，包含该任务的参数
            
        Returns:
            所有任务的执行结果列表
        """
        loop = asyncio.get_event_loop()
        with concurrent.futures.ThreadPoolExecutor() as pool:
            futures = []
            for task_args in tasks:
                if isinstance(task_args, tuple):
                    future = loop.run_in_executor(pool, partial(func, *task_args))
                else:
                    future = loop.run_in_executor(pool, partial(func, task_args))
                futures.append(future)
            return await asyncio.gather(*futures) 