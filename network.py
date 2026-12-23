import numpy as np

class NeuralNetwork:
    def __init__(self, input_size, hidden_size, output_size):
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size
        self.init_scale = 0.5  # Scale for weight initialization
        # Initialize weights and biases
        self.weights_input_hidden = np.random.randn(self.input_size, self.hidden_size)*self.init_scale
        self.bias_hidden = np.random.randn(self.hidden_size)*self.init_scale
        self.weights_hidden_output = np.random.randn(self.hidden_size, self.output_size)*self.init_scale
        self.bias_output = np.random.randn(self.output_size)*self.init_scale

    def sigmoid(self, x):
        return 1 / (1 + np.exp(-x))

    def forward(self, inputs):
        # Forward pass through the network
        hidden_layer = np.dot(inputs, self.weights_input_hidden) + self.bias_hidden
        hidden_layer_activation = np.tanh(hidden_layer)
        output_layer = np.dot(hidden_layer_activation, self.weights_hidden_output) + self.bias_output
        output_layer_activation = self.sigmoid(output_layer)
        return output_layer_activation

    def decide(self, inputs):
        output = self.forward(inputs)
        return output[0] > 0.5  # Return True if output is greater than 0.5, else False

    def copy(self):
        new =  NeuralNetwork(self.input_size, self.hidden_size, self.output_size)
        new.weights_input_hidden = np.copy(self.weights_input_hidden)
        new.bias_hidden = np.copy(self.bias_hidden)
        new.weights_hidden_output = np.copy(self.weights_hidden_output)
        new.bias_output = np.copy(self.bias_output)
        return new

    #sprema sve težine i rezultat u jednu .npz datoteku
    def save(self, path, score):
        np.savez(path,
                 weights_input_hidden=self.weights_input_hidden,
                 bias_hidden=self.bias_hidden,
                 weights_hidden_output=self.weights_hidden_output,
                 bias_output=self.bias_output,
                 score=score)

    #vraća spremljenu mrežu i njezin rezultat
    @staticmethod
    def load(path):
        with np.load(path) as data:
            input_size, hidden_size = data["weights_input_hidden"].shape
            output_size = data["bias_output"].shape[0]
            network = NeuralNetwork(input_size, hidden_size, output_size)
            network.weights_input_hidden = data["weights_input_hidden"]
            network.bias_hidden = data["bias_hidden"]
            network.weights_hidden_output = data["weights_hidden_output"]
            network.bias_output = data["bias_output"]
            return network, int(data["score"])

    def mutate(self, mutation_rate=0.1, sigma = 0.2):
        # Mutate weights and biases with Gaussian noise
        mutation_mask_input_hidden = np.random.rand(*self.weights_input_hidden.shape) < mutation_rate
        self.weights_input_hidden += mutation_mask_input_hidden * np.random.normal(0, sigma, self.weights_input_hidden.shape)

        mutation_mask_bias_hidden = np.random.rand(*self.bias_hidden.shape) < mutation_rate
        self.bias_hidden += mutation_mask_bias_hidden * np.random.normal(0, sigma, self.bias_hidden.shape)

        mutation_mask_weights_hidden_output = np.random.rand(*self.weights_hidden_output.shape) < mutation_rate
        self.weights_hidden_output += mutation_mask_weights_hidden_output * np.random.normal(0, sigma, self.weights_hidden_output.shape)

        mutation_mask_bias_output = np.random.rand(*self.bias_output.shape) < mutation_rate
        self.bias_output += mutation_mask_bias_output * np.random.normal(0, sigma, self.bias_output.shape)

    def crossover(self, other):
        child = NeuralNetwork(self.input_size, self.hidden_size, self.output_size)
        # Crossover weights and biases from two parents
        for i in range(self.weights_input_hidden.shape[0]):
            for j in range(self.weights_input_hidden.shape[1]):
                child.weights_input_hidden[i][j] = self.weights_input_hidden[i][j] if np.random.rand() < 0.5 else other.weights_input_hidden[i][j]

        for i in range(self.bias_hidden.shape[0]):
            child.bias_hidden[i] = self.bias_hidden[i] if np.random.rand() < 0.5 else other.bias_hidden[i]

        for i in range(self.weights_hidden_output.shape[0]):
            for j in range(self.weights_hidden_output.shape[1]):
                child.weights_hidden_output[i][j] = self.weights_hidden_output[i][j] if np.random.rand() < 0.5 else other.weights_hidden_output[i][j]

        for i in range(self.bias_output.shape[0]):
            child.bias_output[i] = self.bias_output[i] if np.random.rand() < 0.5 else other.bias_output[i]

        return child