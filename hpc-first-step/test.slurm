#!/bin/bash
#SBATCH -p akya-cuda
#SBATCH -A KULLANICI_ADINIZ
#SBATCH -J test
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 10
#SBATCH --gres=gpu:1
#SBATCH --time=00:05:00
#SBATCH -o test-%j.out

hostname
nvidia-smi
