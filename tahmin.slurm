#!/bin/bash
#SBATCH -p akya-cuda
#SBATCH -A KULLANICI_ADINIZ
#SBATCH -J tahmin
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 10
#SBATCH --gres=gpu:1
#SBATCH --time=00:05:00
#SBATCH -o tahmin-%j.out

module purge
module load apps/truba-ai/gpu-2024.0
export PYTHONIOENCODING=utf-8
python tahmin.py
