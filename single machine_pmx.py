# tournament
# PMX crossover
# swap mutation

import random

# ------------------------------
# 수정 가능한 파라미터
# ------------------------------
params = {
    'MUT': 0.2,          # 변이확률
    'END': 0.9,          # population의 90%가 같은 chromosome이면 종료
    'POP_SIZE': 20,      # population 크기
    'NUM_OFFSPRING': 10, # 세대마다 생성할 자식 수
    'MAX_GEN': 500       # 최대 세대 수
}

# ------------------------------
# job 12개 데이터
# ------------------------------
jobs = [
    {"job": 1,  "p": 6, "d": 14},
    {"job": 2,  "p": 2, "d":  5},
    {"job": 3,  "p": 8, "d": 17},
    {"job": 4,  "p": 3, "d":  9},
    {"job": 5,  "p": 7, "d": 20},
    {"job": 6,  "p": 4, "d": 11},
    {"job": 7,  "p": 5, "d": 13},
    {"job": 8,  "p": 9, "d": 25},
    {"job": 9,  "p": 1, "d":  4},
    {"job": 10, "p": 6, "d": 18},
    {"job": 11, "p": 3, "d": 10},
    {"job": 12, "p": 2, "d":  7},
]


class GA():
    def __init__(self, parameters, jobs):
        self.params = {}
        for key, value in parameters.items():
            self.params[key] = value

        self.jobs = jobs
        self.num_jobs = len(jobs)

    def get_total_tardiness(self, chromosome):
      

        current_time = 0
        total_tardiness = 0

        for job_idx in chromosome:
            processing_time = self.jobs[job_idx]["p"]
            due_date = self.jobs[job_idx]["d"]

            current_time += processing_time
            tardiness = max(0, current_time - due_date)
            total_tardiness += tardiness

        return total_tardiness

    def get_fitness(self, chromosome):
        
        total_tardiness = self.get_total_tardiness(chromosome)
        fitness = 1 / (1 + total_tardiness)
        return fitness

    def print_average_fitness(self, population):
        total_fitness = 0

        for solution in population:
            total_fitness += solution[1]

        population_average_fitness = total_fitness / len(population)
        print("population 평균 fitness: {}".format(population_average_fitness))

    def sort_population(self, population):
        """
        fitness 기준 내림차순 정렬
        """
        population.sort(key=lambda solution: solution[1], reverse=True)
        return population

    def selection_operater(self, population):
        """
        토너먼트 선택
        """
        tournament_size = 3

        if len(population) < tournament_size:
            tournament_size = len(population)

        mom_candidates = random.sample(population, tournament_size)
        mom_candidates = self.sort_population(mom_candidates)
        mom_ch = mom_candidates[0][0][:]

        dad_candidates = random.sample(population, tournament_size)
        dad_candidates = self.sort_population(dad_candidates)
        dad_ch = dad_candidates[0][0][:]

        return mom_ch, dad_ch

    def crossover_operater(self, mom_cho, dad_cho):
        """
        PMX crossover
        """
        size = len(mom_cho)

        start, end = sorted(random.sample(range(size), 2))
        offspring_cho = [None] * size

        # 1. mom의 일부 구간 복사
        for i in range(start, end + 1):
            offspring_cho[i] = mom_cho[i]

        # 2. dad의 같은 구간 원소를 mapping으로 채움
        for i in range(start, end + 1):
            dad_gene = dad_cho[i]

            if dad_gene not in offspring_cho:
                position = i

                while True:
                    mom_gene = mom_cho[position]
                    position = dad_cho.index(mom_gene)

                    if offspring_cho[position] is None:
                        offspring_cho[position] = dad_gene
                        break

        # 3. 나머지 빈칸은 dad 순서대로 채움
        for i in range(size):
            if offspring_cho[i] is None:
                offspring_cho[i] = dad_cho[i]

        return offspring_cho

    def mutation_operater(self, chromosome):
        """
        swap mutation
        """
        result_chromosome = chromosome[:]

        idx1, idx2 = random.sample(range(len(result_chromosome)), 2)
        result_chromosome[idx1], result_chromosome[idx2] = \
            result_chromosome[idx2], result_chromosome[idx1]

        return result_chromosome

    def replacement_operator(self, population, offsprings):
        """
        기존 population + offspring 중
        fitness가 높은 상위 POP_SIZE개 유지
        """
        result_population = population + offsprings
        result_population = self.sort_population(result_population)
        result_population = result_population[:self.params["POP_SIZE"]]
        return result_population

    def is_converged(self, population):
        """
        같은 chromosome이 END 비율 이상이면 종료
        """
        chromosome_count = {}

        for solution in population:
            chromosome = tuple(solution[0])

            if chromosome not in chromosome_count:
                chromosome_count[chromosome] = 0

            chromosome_count[chromosome] += 1

        max_same_count = max(chromosome_count.values())
        convergence_ratio = max_same_count / len(population)

        return convergence_ratio >= self.params["END"]

    def print_schedule_detail(self, chromosome):
        current_time = 0
        total_tardiness = 0

        print("\n최종 schedule 상세")
        print("sequence(index 기준):", chromosome)
        print("job\tp\td\tC\tT")

        for job_idx in chromosome:
            job_no = self.jobs[job_idx]["job"]
            processing_time = self.jobs[job_idx]["p"]
            due_date = self.jobs[job_idx]["d"]

            current_time += processing_time
            completion_time = current_time
            tardiness = max(0, completion_time - due_date)
            total_tardiness += tardiness

            print("{}\t{}\t{}\t{}\t{}".format(
                job_no,
                processing_time,
                due_date,
                completion_time,
                tardiness
            ))

        print("Total Tardiness:", total_tardiness)

    def print_best_job_sequence(self, chromosome):
        """
        index 기반 chromosome을 실제 job 번호 순서로 변환해서 출력
        """
        job_sequence = [self.jobs[idx]["job"] for idx in chromosome]
        print("best job sequence(job 번호 기준):", job_sequence)

    def search(self):
        generation = 0
        population = []

        # 1. 초기화: 랜덤 permutation 생성
        for i in range(self.params["POP_SIZE"]):
            chromosome = list(range(self.num_jobs))
            random.shuffle(chromosome)

            fitness = self.get_fitness(chromosome)
            population.append([chromosome, fitness])

        population = self.sort_population(population)

        print("initialized population:\n", population, "\n")

        stop_reason = ""

        while True:
            generation += 1
            offsprings = []

            for i in range(self.params["NUM_OFFSPRING"]):
                # 2. 선택
                mom_ch, dad_ch = self.selection_operater(population)

                # 3. 교차
                offspring_ch = self.crossover_operater(mom_ch, dad_ch)

                # 4. 변이
                mut_rate = self.params["MUT"]
                if mut_rate > 1:
                    mut_rate = mut_rate / 100

                if random.random() < mut_rate:
                    offspring_ch = self.mutation_operater(offspring_ch)

                offspring_fitness = self.get_fitness(offspring_ch)
                offsprings.append([offspring_ch, offspring_fitness])

            # 5. 대치
            population = self.replacement_operator(population, offsprings)

            best_chromosome = population[0][0]
            best_fitness = population[0][1]
            best_tardiness = self.get_total_tardiness(best_chromosome)

            print("generation: {}".format(generation), end="\t")
            self.print_average_fitness(population)
            print("현재 best sequence(index 기준): {}, total tardiness: {}".format(
                best_chromosome, best_tardiness
            ))
            self.print_best_job_sequence(best_chromosome)

            # 6. 종료 조건
            if self.is_converged(population):
                stop_reason = "수렴 조건 만족"
                break

            if generation >= self.params["MAX_GEN"]:
                stop_reason = "최대 세대 수 도달"
                break

        final_chromosome = population[0][0]
        final_fitness = population[0][1]
        final_tardiness = self.get_total_tardiness(final_chromosome)

        print("\n탐색 완료")
        print("종료 사유:", stop_reason)
        print("최종 세대수:", generation)
        print("최종 해(index 기준):", final_chromosome)
        self.print_best_job_sequence(final_chromosome)
        print("최종 fitness:", final_fitness)
        print("최종 total tardiness:", final_tardiness)

        self.print_schedule_detail(final_chromosome)


if __name__ == "__main__":
    ga = GA(params, jobs)
    ga.search()